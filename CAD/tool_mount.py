"""Does the quick tool mount hold, and does it still work with every part a little off? Hand sums from the sizes in dims.py, and finite elements for the
lock ring (CAD/ring.py).

Run:  python CAD/tool_mount.py          (half a minute)

Three balls in the tool sit on six pins in the tool flange. Three stacks of disc springs behind the lock ring pull the tool onto them. As long as
all six contacts are pressed, the tool sits as firmly as if it were one piece with the arm; so no contact may lift at work. After a knock that lifts one,
the tool falls back into place, but its tip is measured again.

The contacts are taken without friction, which would only help. Nothing here has been measured.
"""

from __future__ import annotations

import functools
import math
import os
import sys
import tomllib
from pathlib import Path

import numpy as np
from scipy.interpolate import RegularGridInterpolator

HERE = Path(__file__).resolve().parent
sys.path[:0] = [p for p in (str(HERE), str(HERE.parent / "arm")) if p not in sys.path]
import dims as D  # noqa: E402
import mounts  # noqa: E402
import ring as lock_ring  # noqa: E402
import sizing  # noqa: E402
from workers import side_by_side  # noqa: E402

HOLDS = 3.3                     # N·m: what a tool's weight may ask of the mount, held level: kg x 9.81 x metres from the tool face. Every tool keeps to it
SPRING = (12.5, 6.2, 0.35, 0.45)        # mm: outside, inside, thick, cone's height (DIN 2093; GB/T 1972)
SPREAD = (0.925, 1.25)          # a disc spring's force may be this much off (DIN 2093, thinner than 1.25 mm)
RUB = (0.08, 0.15)              # greased steel on steel (assumed)
_READ = tomllib.loads((HERE.parent / "arm" / "buses.toml").read_text(encoding="utf-8"))
ENDS = _READ["touch"]["ring"]   # J6 takes a push of this share of its torque for the end of the ring's way
LOSES = 0.4                     # what J6's gear may lose at worst (assumed: EYOU gives no figure). Its limits in arm/arm.toml count with the share in arm/buses.toml
STEP, RAMP = (math.degrees(math.atan2(up, along)) for up, along in ((D.RING_SEAT, D.RING_WAY[1] - D.RING_WAY[0]), (D.RING_DROP, D.RING_WAY[2] - D.RING_WAY[1])))
#                                 degrees: what the heads climb out of their seats as the ring opens, and up the ramp as it shuts
SLOPE = max(STEP, RAMP)         # the steepest thing on the ring: what a sum takes that does not ask which way it turns
RATED = 4.2                     # GPa a ball bearing's balls may press at rest (ISO 76)
SWITCH = (1.3, -4.25, 0.2)      # the small switch under the ring (Omron D2F-01L3, its sheet's page 4): radius of its lever's round end, mm; how far that stands to the side of the
                                # switch's middle as it clicks, towards smaller angles; and how much it goes back towards the middle for each mm it comes out
CLICKS_BACK = (0.15, 0.45)      # mm it comes out until it clicks open: the least assumed, the most from its sheet
PROVEN, READS = _READ["present"]["shuts"], 0.15        # degrees from locked at which the switch has to say shut, as the arm reads it at every tool it takes, and how well it reads. The first three say
                                # whether it was set right (docs/tool-change.md)
KEY = 8.0                       # mm: the hex key between a lever end and the rest beside it, with which the switch is set (arm/order.toml). With it the switch has to say shut
WASHER, WASHERS = 0.8, 0.1      # mm: a wide M3 washer laid beside the key, and how much its thickness varies (DIN 9021). With both the switch has to say open
_LONG = D.BRIDGE_TONGUE[0] - D.BRIDGE_TONGUE[1] - math.sqrt(D.BRIDGE_INNER ** 2 - (D.SWITCH_BAY[1] / 2) ** 2)       # mm along the slide between the two places where the bay's walls stop the bridge
_BESIDE = SWITCH[1] - D.BRIDGE_SCREW[0] * math.sin(math.radians(D.BRIDGE_SCREW[1] - D.SWITCH_AT))      # mm to the side from the bridge's screw to the lever's end
DRAGGED = (0.0, D.BRIDGE_PLAY[1] / _LONG * _BESIDE)      # mm that the lever comes further out as the bridge's screw is tightened and turns it: from not at all to as far as the bay's walls let it
TRIES = 6                       # so often it is set again until both are right
RING_AIR = (0.10, 0.175)        # mm to each side between the ring and its hub, as made: CAD/dims.py, at RING_BORE
SET_OFF = dict(side=0.15, key=0.10, push=0.06, slip=0.05, click=0.02, lever=0.30)      # mm that may be off as the switch is set: lever end and rest; the key; how hard it is squeezed (one way);
                                # how exactly the bridge is pushed; where the switch clicks from one time to the next; and its lever's end to the side (all assumed)
SEAT_OFF = 0.1                  # mm that a seat may lie off along the ring, and a head on the tool plate
RING_YIELD = 750.0              # MPa, 42CrMo4 bought quenched and tempered, the ring's: EN 10083-3's figure for 16 to 40 mm, from memory; thinner plate has more
# What the drawings ask, mm, each to both sides (docs/accuracy.md), and what is bought
EXACT = 0.05                    # the flange's wall, its posts' length, the pins' pockets (deep, wide), the ball holes' depth, the ring's seats
PLATE = 0.10                    # the lock ring's thickness
SHOULDER = (0.0, 0.25)          # a shoulder screw's length over its name (Ganter's ISO 7379)
PIN_AIR = 0.5                   # what a pin needs all round in the tool plate: its room's wall may be 0.2 off, and the pin may lie 0.3 nearer, as far as the flange's own pocket lets it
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


def lever(opened, off, side=0.0):
    """mm the lever of the switch stands further out than on the ring's round bore, with the ring this many degrees open and off its middle by so many mm: + pushes the lever in; its own
    end off to the side by so many mm. In the switch's frame: out along its angle, and to the side."""
    (tip, beside, sways), (first, r, wide), bore = SWITCH, D.RING_PRESSES, D.RING_BORE / 2
    rim, edge = np.radians(np.linspace(-100, 100, 201)), math.radians(first - opened - D.SWITCH_AT)     # where the wide part of the bore begins
    middle, end = (r - wide / 2) * np.array([math.cos(edge), math.sin(edge)]), wide / 2 + 1e-9
    shut = math.sqrt((bore - tip) ** 2 - beside ** 2)

    def fits(out):
        x, y = shut + out + off + tip * np.cos(rim), beside + side + sways * (out - 0.5) + tip * np.sin(rim)
        far = np.hypot(x, y)
        return ((far <= bore + 1e-9) | (np.hypot(x - middle[0], y - middle[1]) <= end) | ((np.arctan2(y, x) >= edge) & (far <= r + 1e-9))).all()
    low, high = -2.0, r - bore + 1.0
    for _ in range(30):
        low, high = ((low + high) / 2, high) if fits((low + high) / 2) else (low, (low + high) / 2)
    return low


def set_at(washer=0.0):
    """Degrees from locked at which the key holds the ring: lever end and rest are both round there."""
    a, b = D.RING_LEVER[0] - D.RING_LEVER[1] / 2, D.REST[0] - D.REST[1] / 2
    return math.degrees(math.acos((a * a + b * b - (KEY + washer + (D.RING_LEVER[1] + D.REST[1]) / 2) ** 2) / (2 * a * b))) - (D.RESTS[0] - D.RING_LEVERS[0])


def leaves(out, along, edge=None):
    """Degrees from locked at which a head's rim meets the edge of its seat and begins to climb: for each head that stands so far off its place, outwards and along the ring's way, mm."""
    turn, edge = math.radians(D.RING_SEAT_TILT), D.RING_WAY[0] if edge is None else edge
    rim = np.radians(np.arange(30, 151, 1.0))
    x, y = D.STUD_HEAD / 2 * np.cos(rim), D.STUD_HEAD / 2 * np.sin(rim)
    low, high = np.zeros(len(out)), np.full(len(out), 8.0)
    for _ in range(13):
        middle = (low + high) / 2
        a = np.radians(middle)
        px, py = (D.MOUNT_AT * np.cos(a) + out)[:, None] + x, (D.MOUNT_AT * np.sin(a) + along)[:, None] + y
        over = -px * math.sin(turn) + py * math.cos(turn) > edge - D.MOUNT_AT * turn               # past the edge, and beside the neck's slot, where the ring has metal
        meets = (over & (abs(np.hypot(px, py) - D.MOUNT_AT) > D.RING_NECK / 2)).any(1)
        low, high = np.where(meets, low, middle), np.where(meets, middle, high)
    return low


@functools.lru_cache
def latch(count=20_000):
    """Switches set by key and washer, everything somewhere inside its tolerance and the ring anywhere on its hub, mostly against it: which of them pass the arm's first three readings, and of one
    more lock with each: degrees from locked at which it tells the ring shut; at which the first head leaves its seat; at which it tells the ring open; how many mm past its click a
    locked ring holds it; and how many mm further than it needs an open one lets it out."""
    luck = np.random.default_rng(1)
    off = lambda by: luck.uniform(-by, by, count)
    by, air = SET_OFF, luck.uniform(*RING_AIR, count)
    ways, offs, sides, beside = np.arange(-1, 14, 0.1), np.linspace(-0.2, 0.2, 5), np.linspace(-0.3, 0.3, 5), off(by["lever"])
    table = RegularGridInterpolator((ways, offs, sides), np.array([[[lever(a, o, b) for b in sides] for o in offs] for a in ways]))
    out = lambda at, lies: table(np.column_stack([np.clip(at, ways[0], ways[-1]), np.clip(lies, -0.2, 0.2), beside]))        # lever(), read from its table

    def lies():                                              # where the ring's middle is: three in ten lie free
        far = np.where(luck.uniform(0, 1, count) < .7, air, air * np.sqrt(luck.uniform(0, 1, count)))
        way = luck.uniform(0, 2 * np.pi, count)
        return lambda angle: far * np.cos(way - math.radians(angle))

    def clicks(level, there):
        low, high = np.full(count, ways[0]), np.full(count, ways[-1])
        for _ in range(13):
            middle = (low + high) / 2
            pressed = out(middle, there) <= level
            low, high = np.where(pressed, middle, low), np.where(pressed, high, middle)
        return low
    # set: the ring lies as it likes, the key holds it by a lever end, whose way along the key counts, and the bridge's screw drags the switch along. Then key and washer say whether it is right
    per, ends, key, washer = 1 / (D.RING_LEVER[0] - D.RING_LEVER[1] / 2), off(by["side"]), off(by["key"]), WASHER + off(WASHERS)

    def gauged(more):
        there = lies()
        return out(set_at() + np.degrees((more + ends + key + luck.uniform(0, by["push"], count) - there(90 - set_at())) * per), there(D.SWITCH_AT)) + off(by["click"])
    level, wrong = np.zeros(count), np.ones(count, bool)
    for _ in range(TRIES):
        level = np.where(wrong, gauged(0.0) + off(by["slip"]) + luck.uniform(*DRAGGED, count), level)
        wrong &= ~((gauged(0.0) <= level) & (gauged(washer) > level))
    back = luck.uniform(*CLICKS_BACK, count)
    seats_off = [(off(SEAT_OFF), off(SEAT_OFF) + off(EXACT)) for _ in D.MOUNT_STUDS]

    def lock():                                              # and used, the ring lying some other way each time
        now, later = lies(), lies()
        shut = clicks(level + off(by["click"]), now(D.SWITCH_AT))
        seats = np.min([leaves(now(a) + there, now(a + 90) + along) for a, (there, along) in zip(D.MOUNT_STUDS, seats_off)], 0)
        return shut, seats, clicks(level + back, later(D.SWITCH_AT)), level - out(np.zeros(count), now(D.SWITCH_AT)), out(np.full(count, ways[-1]), later(D.SWITCH_AT)) - level - back
    passes = ~wrong
    for _ in range(3):
        shut, _, _, held_in, let_out = lock()
        reads = shut + off(READS)
        passes &= (reads > PROVEN[0]) & (reads < PROVEN[1]) & (held_in > 0) & (let_out > 0)
    return passes, *lock()


def switch_tells():
    """Degrees from locked at which a switch that the arm has proven tells the ring shut as it closes, earliest and latest, and tells it open as it opens: all but one lock in a hundred
    at either end."""
    passes, shut, _, opened, _, _ = latch()
    return tuple(float(v) for v in (*np.percentile(shut[passes], (1, 99)), *np.percentile(opened[passes], (1, 99))))


def climbs():
    """Degrees from locked at which the first of the three heads begins to climb out of its seat as the ring opens: earliest and in the middle of what the tolerances give, and latest."""
    return tuple(float(v) for v in np.percentile(latch()[2], (0.1, 50, 99.9)))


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


def told_wrong():
    """How many switches do not pass as they are set, and of the locks with those that do, how many the switch tells wrong: in %."""
    passes, shut, seats, _, held_in, let_out = latch()
    share = lambda bad: 100 * float(bad[passes].mean())
    return [("a switch is set by key and washer and does not pass the arm's proof", 100 * float((~passes).mean()), 15.0), ("proven: it says shut, a head is still out", share(shut > seats), 0.1),
            ("proven: it says of a locked ring that it is open, lever worn 0.05", share(held_in < 0.05), 1.0), ("proven: it says of an open ring that it is shut", share(let_out < 0), 1.0)]


def pins_clear():
    """mm of air that the least free of the flange's six pins has in the tool plate, by its STEP file. One that touches keeps its ball off its seat."""
    import bought
    import solids
    from OCP.BRepExtrema import BRepExtrema_DistShapeShape
    plate = solids.tool_parts()["tool plate"]
    pins = [s for s in bought.shapes({"tool plate"}) if s["name"].startswith("tool mount, seat pin")]
    if len(pins) != 6:
        raise RuntimeError(f"{len(pins)} seat pins in arm/bought.toml, not six")
    return min(BRepExtrema_DistShapeShape(plate, solids.cylinder(*s["ends"], D.SEAT_PIN)).Value() for s in pins)


def hardest(j6=None):
    """N·m: the most that J6 turns the lock ring with, at its limit there and with a gear that loses only 10 %. At the end of the ring's way it pushes so hard in every change."""
    j6 = j6 or next(j for j in sizing.load(HERE.parent / "arm" / "arm.toml", HERE.parent / "arm" / "joints.toml")[1] if j["name"] == "J6")
    return sizing.STRONG_GEAR * j6["lock_torque"]


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    arm, joints, _ = sizing.load(HERE.parent / "arm" / "arm.toml", HERE.parent / "arm" / "joints.toml")
    j6 = next(j for j in joints if j["name"] == "J6")
    now, low, high = spring(LOCKED), *(f * spring(LOCKED) for f in SPREAD)
    strong = SPREAD[1] * spring(RIDGE)
    still = [(lock_ring.LOCKED, strong), (lock_ring.RIDGE, strong), (lock_ring.PAST, strong), (lock_ring.LOCKED, now), (lock_ring.RIDGE, spring(RIDGE))]
    most6 = hardest(j6)
    turned = lock_ring.turnings(strong, SLOPE, RUB[1]) + lock_ring.jammed(strong, most6, RUB[1]) + lock_ring.jammed(strong, 2 * most6, RUB[1])
    os.environ.setdefault("MKL_NUM_THREADS", "4")
    with side_by_side(4) as pool:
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
    seats = latch()[2]
    print(f"The switch under the ring, set with the {KEY:g} mm key at {set_at():.1f} degrees and still open with a washer beside it at {set_at(WASHER):.1f}, tells it shut from {first:.1f} to {shut:.1f} degrees on, as it closes, and open from {soon:.1f} to {late:.1f}, as it opens: "
          f"by how it was set and how the ring lies on its hub. The heads are in their seats from {np.percentile(seats, 0.1):.1f} to {np.percentile(seats, 99.9):.1f}")
    out = [("a ball lifting: the heaviest tool, held level as the arm speeds up; weakest springs", quick * HOLDS, HOLDS * until_lift(low, **heavy), "N·m", 1.3),
           ("a ball lifting: J6 twisting at its drive's limit, its gear losing only 10 %, no tool's weight; weakest springs", sizing.STRONG_GEAR * j6["torque_limit"], until_lift(low, twist=1.0), "N·m", 1.0),
           ("a ball pressing its pin, heaviest tool, strongest springs", hertz(most(high, **heavy))[0], RATED, "GPa", 1.0),
           (f"opening the ring by J6, its gear losing {100 * LOSES:.0f} %, most friction, strongest springs", turning(SPREAD[1] * spring(RIDGE), RUB[1], STEP), (1 - LOSES) / sizing.BEST_GEAR * most6, "N·m", 1.5),
           ("the same, before J6 pushes so hard that it takes it for the end of the ring's way", turning(SPREAD[1] * spring(RIDGE), RUB[1], STEP), ENDS * (1 - LOSES) / sizing.BEST_GEAR * most6, "N·m", 1.2),
           ("shutting it, up the top of the ramps, before J6 takes that for the end", turning(SPREAD[1] * spring(RIDGE), RUB[1], RAMP), ENDS * (1 - LOSES) / sizing.BEST_GEAR * most6, "N·m", 1.2),
           ("the ring bent between springs and screws, strongest springs", max(mpa for mpa, _ in found[:3]), RING_YIELD, "MPa", 1.5),
           (f"the same, and a holder's studs turn it over the edge with {lock_ring.studs(strong, SLOPE, RUB[1])[0]:.0f} N, at worst on one lever end alone", max(mpa for mpa, _ in found[5:11]), RING_YIELD, "MPa", 1.5),
           (f"at the end of its way or jammed, J6 pushing with all it has, {lock_ring.pushed(most6):.0f} N at the studs", max(mpa for mpa, _ in found[11:23]), RING_YIELD, "MPa", 1.5),
           ("the same as it comes, all at once: counted twice", max(mpa for mpa, _ in found[23:]), RING_YIELD, "MPa", 1.3)]
    print("\nOf mounts made as the drawings ask, with shoulder screws of the usual tolerance:")
    bad = 0
    bends = [float(np.mean(at_springs)) for _, at_springs in found[3:5]]
    print(f"  (the springs bend the ring back by {bends[0]:.2f} mm locked, {bends[1]:.2f} on the ridge)")
    for what, part, most_ in heights(bends) + told_wrong():
        bad += part > most_
        print(f"  {'pass' if part <= most_ else 'FAIL'}  {what:<52} {part:5.2f} %, at most {most_:g} asked")
    air = pins_clear()
    bad += air < PIN_AIR
    print(f"  {'pass' if air >= PIN_AIR else 'FAIL'}  air round the flange's pins in the tool plate, by the drawing    {air:.2f} mm, at least {PIN_AIR:g} asked")
    print()
    for what, asked, stands, unit, wanted in out:
        ok = stands / asked >= wanted
        bad += not ok
        print(f"  {'pass' if ok else 'FAIL'}  {what:<100} {asked:6.1f} of {stands:6.1f} {unit:<4} x{stands / asked:.2f}, x{wanted:g} asked")
    print("\nVerdict:", f"FAIL, {bad}" if bad else f"pass, for tools of up to {HOLDS} N·m")
    return int(bool(bad))


if __name__ == "__main__":
    raise SystemExit(main())
