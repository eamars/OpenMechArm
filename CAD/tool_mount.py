"""Does the quick tool mount hold, and does it still work with every part a little off? Hand sums from the sizes in dims.py, and finite elements for the
lock ring and the flange's wall (CAD/ring.py).

Run:  python CAD/tool_mount.py          (two minutes)

Three balls in the tool sit on six pins in the tool flange. J6 turns while a holder keeps the lock ring still, three shallow ramps in the ring run up on three
pads in the flange's wall, and the ring draws the tool's three screw heads back and the tool onto its balls. It bends a little and is the lock's only spring; friction holds it. As long as
all six contacts are pressed, the tool sits as firmly as if it were one piece with the arm; so no contact may lift at work. After a knock that lifts one,
the tool falls back into place, but its tip is measured again.

Turns of the ring are counted from open here, unless it says "from shut": then from the angle it is drawn at, dims.MOUNT_TURN from open.
The six contacts are taken without friction, which would only help. Nothing here has been measured.
"""

from __future__ import annotations

import functools
import math
import os
import sys
import tomllib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [p for p in (str(HERE), str(HERE.parent / "arm")) if p not in sys.path]
import dims as D  # noqa: E402
import mounts  # noqa: E402
import ring as lock  # noqa: E402
import sizing  # noqa: E402

ASKS = 10.0                     # N·m: what a tool may ask of the mount in all, its twist about J6's axis and twice its tip, those of its weight and of its work (docs/mechanics.md, "The tool mount")
HOLDS = 3.3                     # N·m: what a tool's weight may ask of the mount, held level: kg x 9.81 x metres from the tool face. Every tool keeps to it
KNOCK = 42.0                    # N·m: all that J6's bearing stands (arm/joints.toml, bending_moment)
RUB = (0.08, 0.15)              # greased, POM on hard coat and steel on hard coat (assumed; no measured figure was found for either)
DRY = (0.35, 0.15)              # and on the pads and under the heads once the grease is gone: the most that a dealer names for POM (ADR-021)
LOSES = 0.4                     # what J6's gear may lose at worst (assumed: EYOU gives no figure). Its limits in arm/arm.toml count with the share in arm/buses.toml
DENTS = (0.001, 0.005)          # mm a contact of ball and pin may be dented for good: at work, and by a knock, after which the tool is measured again anyway
CREEPS = 0.19                   # the share of its pull that a shut lock loses by the pads' creep, within five years and up to 80 degrees (ADR-021)
SWITCH = (1.3, -4.25, 0.2)      # the small switch under the ring (Omron D2F-01L3, its sheet's page 4): radius of its lever's round end, mm; how far that stands to the side of the
                                # switch's middle as it clicks, towards smaller angles; and how much it goes back towards the middle for each mm it comes out
CLICKS_BACK = (0.15, 0.45)      # mm it comes out until it clicks open: the least assumed, the most from its sheet
KEY = 6.0                       # mm: the hex key between the open ring's stop and the lever's neck beside it, with which the switch is set
SET_OFF = dict(side=0.15, key=0.10, slip=0.10, click=0.02, lever=0.30)      # mm that may be off as the switch is set: stop and neck; the key; how exactly the bridge is pushed and what its screw
                                # drags along; where the switch clicks from one time to the next; and its lever's end to the side (all assumed)
READS = 0.15                    # degrees: how well the arm reads where the switch changes
RING_AIR = (0.10, 0.30)         # mm to each side between the ring and its hub, both to 0.1
RING_YIELD, WALL_YIELD = 450.0, 275.0       # MPa: 7075-T651 plate of 6 to 12.5 mm at the least (Smiths Metal's sheet for L95); 6061-T651
PAD_YIELD = 45.0                # MPa, POM at 80 degrees (Hostaform's product manual, figure 3); 54 at 60
# What the drawings ask, mm, each to both sides (docs/accuracy.md), and what is bought
EXACT = 0.05                    # the pins' pockets (deep, wide), the ball holes' depth, and the four heights between a pad's pocket and the ring's back
BOWED = 0.10                    # the lock ring's back, which stays as its plate is supplied: how flat it is, lying free
AROUND = 0.10                   # the places of heads, ways, pads and levers
WASHER = 0.10                   # a washer's thickness (ISO 7089, M4: 0.7 to 0.9)
SHOULDER = (0.0, 0.25)          # a shoulder screw's length over its name (Ganter's ISO 7379)
GIVES = 1.28e-4                 # mm the ring gives for each N at the three heads together, and the wall, the screws and the contacts with it: from the finite elements, which main() holds it against
APART = 0.028                   # mm, by which the three places of one mount differ, one standard deviation: one bag of screws and washers, one clamping for pockets and ramps (assumed)
PIN_AIR = 0.5                   # what a pin needs all round in the tool plate: its room's wall may be 0.2 off, and the pin may lie 0.3 nearer, as far as the flange's own pocket lets it
GLUE = (0.0, 0.03)              # under a pin or a ball (assumed)
MOUNTS = 100_000                # so many are drawn by lot
PIN_UP = D.FLANGE - D.SEAT_DEEP + D.SEAT_PIN / 2        # the pins' axes and the balls' middles over J6's output
BALL_UP = PIN_UP + (D.BALL + D.SEAT_PIN) / 2 * math.cos(math.radians(45))
FACE = D.FLANGE + D.MOUNT_GAP                           # the tool face
BACK = D.RING_BACK                                      # the shut ring's back, as drawn


@functools.lru_cache
def _j6():
    return next(j for j in sizing.load(HERE.parent / "arm" / "arm.toml", HERE.parent / "arm" / "joints.toml")[1] if j["name"] == "J6")


def arrives():
    """The least and the most share of the torque asked of J6 that gets to the ring: its limit is set in the motor, before the gear."""
    return (1 - LOSES) * sizing.STRONG_GEAR / sizing.BEST_GEAR, sizing.STRONG_GEAR


def pull(torque, pads, heads):
    """N at the three heads together, with so many N·m at the ring: it slides up the ramps on the pads and flat on the heads, at these two frictions."""
    return 1000 * torque / (D.MOUNT_AT * (np.tan(math.radians(D.RAMP_SLOPE) + np.arctan(pads)) + heads))


def opens(force, pads, heads):
    """N·m at the ring that turn it open again under this pull. Above zero: it stays shut by itself."""
    return force * D.MOUNT_AT * (np.tan(np.arctan(pads) - math.radians(D.RAMP_SLOPE)) + heads) / 1000


def pulls():
    """N at the three heads together after J6 has shut the lock: the least once the pads run dry, the least and the most with grease."""
    asked, (least, most) = _j6()["shut_torque"], arrives()
    return tuple(float(pull(asked * share, *rub)) for share, rub in ((least, DRY), (least, (RUB[1],) * 2), (most, (RUB[0],) * 2)))


def pairs():
    """The way each of the six pins pushes its ball, and the ball's middle: in the arm's directions, from the middle of the tool face, mm."""
    middle = np.array(mounts.on_flange(0, 0, FACE))
    for angle in D.MOUNT_SEATS:
        at = np.array(mounts.on_flange(D.MOUNT_AT, angle, BALL_UP)) - middle
        side = np.array(mounts.on_flange(D.MOUNT_AT, angle, BALL_UP, 1.0)) - middle - at
        for k in (-1, 1):
            yield (k * side + np.array([1.0, 0, 0])) / math.sqrt(2), at


ROWS = np.array([np.concatenate([n, np.cross(p, n)]) for n, p in pairs()])


def contacts(heads, moment=0.0, push=0.0, twist=0.0, roll=0.0):
    """N on each of the six contacts. heads = N at each of the three heads; a tool held level that weighs `push` N and asks `moment` N·m, with J6 turned
    by `roll` degrees; twist about J6's axis, N·m. Below zero: that contact has lifted."""
    down = np.array([0.0, math.sin(math.radians(roll)), math.cos(math.radians(roll))])
    load = np.concatenate([push * down, 1000 * moment * np.cross([1.0, 0, 0], down)]) + np.array([0, 0, 0, 1000 * twist, 0, 0])
    for angle, n in zip(D.MOUNT_STUDS, heads):
        at = np.array(mounts.on_flange(D.MOUNT_AT, angle, FACE)) - np.array(mounts.on_flange(0, 0, FACE))
        load += np.concatenate([[-n, 0, 0], np.cross(at, [-n, 0, 0])])
    return np.linalg.solve(ROWS.T, -load)


ROUND = range(0, 360, 5)


def room(total, tip=0.0):
    """N·m a tool may be twisted by about J6's axis, either way, before the first ball lifts, while it is tipped by `tip` N·m, whatever way J6 is turned. total = N at the three heads together."""
    heads, out = np.full(3, total / 3), []
    for a in ROUND:
        now = contacts(heads, tip, 10 * tip, roll=a)
        for way in (1.0, -1.0):
            out += [-n / d for n, d in zip(now, contacts(heads, tip, 10 * tip, way, a) - now) if d < -1e-9]
    return max(min(out), 0.0)


def moved(total, tip, twist, roll=0.0):
    """The tool on its six contacts and the three heads, each a spring, a contact only as long as it is pressed: how far it goes under this load, 3 mm and 3 rad, at the middle of its face; and mm
    that the ball furthest from its pins stands off. The ring's give is GIVES, a contact's is Hertz's at rest."""
    heads = np.full(3, total / 3)
    rest = contacts(heads)
    stiff, k = 1.5 * rest / np.array([hertz(n)[1] for n in rest]), 1 / (3 * GIVES)
    middle = np.array(mounts.on_flange(0, 0, FACE))
    out = np.array([np.concatenate([[1.0, 0, 0], np.cross(np.array(mounts.on_flange(D.MOUNT_AT, a, FACE)) - middle, [1.0, 0, 0])]) for a in D.MOUNT_STUDS])
    load = rest @ ROWS - contacts(heads, tip, 10 * tip, twist, roll) @ ROWS            # what comes on top of the heads' pull
    u = np.zeros(6)
    for _ in range(200):
        press = rest - stiff * (ROWS @ u)
        on = press > 0
        left = ROWS.T @ (press * on) - out.T @ (heads + k * (out @ u)) + load
        if np.abs(left).max() < 1e-6:
            break
        step = np.linalg.solve((ROWS.T * (stiff * on)) @ ROWS + k * out.T @ out + 1e-3 * np.eye(6), left)
        u = u + step * min(1.0, 0.05 / max(np.abs(step[:3]).max(), D.MOUNT_AT * np.abs(step[3:]).max()))
    else:
        raise RuntimeError("the tool finds no rest on its balls")
    return u, max(0.0, float((-press / stiff).max()))


def walks(total, rub):
    """A twist that swings moves the heads to and fro on the ring. They take it along towards open more easily than towards shut, as it goes down its ramps that way. N·m from the lowest to the
    highest twist up to which the heads' screws and the pads give instead, and the ring stays: with stiff ones, and with soft ones (both by hand sums, good to a factor of three)."""
    swing = total * (rub + math.tan(math.atan(rub) - math.radians(D.RAMP_SLOPE)))              # N between dragging it on towards shut, where the heads slide, and towards open, where the ring does
    each = D.MOUNT_AT * abs(moved(total, 0.0, 1.0)[0][3])                                    # mm the heads go for each N·m
    bends = math.pi * D.STUD ** 4 / 64 * 205e3 / D.STUD_LONG ** 3                             # N/mm for each unit of how its two ends are held
    pad = 1000.0 * D.PAD[0] * D.PAD[1]                                                       # N: POM's 1,000 MPa in shear on a pad's face
    return tuple(swing * (1 / (3 * hold * bends) + high / (3 * pad)) / each for hold, high in ((12, D.PAD_OUT), (3, D.PAD_OUT + D.PAD_DEEP)))


def dent(force):
    """mm for good, ball and pin together, both of bearing steel: Palmgren's rule (Harris, Rolling Bearing Analysis)."""
    return 1.3e-7 * force ** 2 / D.BALL * (2 / D.BALL + 2 / D.SEAT_PIN) * (2 / D.BALL)


def until_lift(heads, **grows):
    """How many times these loads may grow before a contact lifts, whatever way J6 is turned."""
    rest = contacts(heads)
    return min(-rest[i] / d for a in ROUND for i, d in enumerate(contacts(heads, roll=a, **grows) - rest) if d < -1e-9)


def lifts(heads):
    """N·m at which the first ball comes off, whichever way a tool is tipped, for rows of three heads' pulls: by balance alone."""
    h, b = (np.column_stack([np.ones(3), [lock.spot(a) for a in at]]) for at in (D.MOUNT_STUDS, D.MOUNT_SEATS))
    rest, tip = np.linalg.solve(b.T, (np.atleast_2d(heads) @ h).T), np.linalg.solve(b.T, 1000 * np.eye(3)[:, 1:])
    return (rest / np.hypot(*tip.T)[:, None]).min(0)


def hertz(force):
    """GPa where a ball meets a pin, and how far they approach, mm (Brewe and Hamrock's fit)."""
    r1, r2, e = D.BALL / 2, D.SEAT_PIN / 2, 208e3 / (1 - .3 ** 2)
    rx, ry = 1 / (1 / r1 + 1 / r2), r1
    r, k = 1 / (1 / rx + 1 / ry), 1.0339 * (ry / rx) ** 0.636
    ell, f = 1.0003 + 0.5968 * rx / ry, 1.5277 + 0.6023 * math.log(ry / rx)
    a = (6 * k ** 2 * ell * force * r / (math.pi * e)) ** (1 / 3)
    return 1.5 * force / (math.pi * a * a / k) / 1000, f * (9 / (2 * ell * r) * (force / (math.pi * k * e)) ** 2) ** (1 / 3)


def give():
    """How much the seats give: 6 x 6, N and N·mm in, mm and rad out, at the middle of the tool face, in the arm's directions. With the least pull."""
    force = float(contacts([pulls()[1] / 3] * 3).mean())
    return np.linalg.inv(ROWS.T @ ROWS * 1.5 * force / hertz(force)[1])


def bore(angle):
    """How far out the ring's bore is where the switch feels it, at an angle of the open ring."""
    out, first, last, end = D.RING_BAY
    angle = (np.asarray(angle, float) + 180) % 360 - 180
    a, b = (np.array([r * math.cos(math.radians(q)), r * math.sin(math.radians(q))]) for r, q in ((out, last), (D.RING_BORE / 2, end)))       # the flank is straight
    n = np.array([b[1] - a[1], a[0] - b[0]])
    flank = (n @ a) / (n[0] * np.cos(np.radians(angle)) + n[1] * np.sin(np.radians(angle)))
    return np.where((angle <= first) & (angle >= last), out, np.where((angle < last) & (angle > end), flank, D.RING_BORE / 2))


def lever(opened, off, side=0.0):
    """mm the lever of the switch stands further out than on the ring's round bore, with the ring turned open by so many degrees from shut and off its middle by so many mm: + pushes the lever in;
    its own end off to the side by so many mm. In the switch's frame: out along its angle, and to the side."""
    (tip, beside, sways), turned, round_ = SWITCH, D.MOUNT_TURN - opened, D.RING_BORE / 2
    rim, shut = np.radians(np.linspace(-100, 100, 201)), math.sqrt((round_ - tip) ** 2 - beside ** 2)

    def fits(out):
        x, y = shut + out + off + tip * np.cos(rim), beside + side + sways * (out - 0.5) + tip * np.sin(rim)
        return (np.hypot(x, y) <= bore(D.SWITCH_AT + np.degrees(np.arctan2(y, x)) - turned) + 1e-9).all()
    low, high = -2.0, D.RING_BAY[0] - round_ + 1.0
    for _ in range(30):
        low, high = ((low + high) / 2, high) if fits((low + high) / 2) else (low, (low + high) / 2)
    return low


def begins():
    """Degrees from open at which the ring begins to pull at a tool that sits: everything as drawn, the shoulder screws as long as they are on the average."""
    head = FACE - D.STUD_WASHER[2] - D.STUD_LONG - sum(SHOULDER) / 2
    return D.RAMP_ENDS - (head + D.RING - D.FLANGE_WALL + D.PAD_OUT) / D.RAMP_RISE


def pulls_at(turned):
    """N at the three heads together, with the ring turned so many degrees from open and a tool that sits: the ring bends."""
    return np.maximum(turned - begins(), 0.0) * D.RAMP_RISE / GIVES


def pushed(torque):
    """What a holder's studs push together, N, as J6 turns the ring with so many N·m: a lever's round end lies against a stud's."""
    out, side, _ = D.HOLDER_STUDS
    middle, apart = D.RING_LEVER[0] - D.RING_LEVER[1] / 2, (D.RING_LEVER[1] + D.HOLDER_STUD) / 2
    turned = math.atan2(side, out) - math.acos((out ** 2 + side ** 2 + middle ** 2 - apart ** 2) / (2 * middle * math.hypot(out, side)))
    way = (out - middle * math.cos(turned)) / apart, (side - middle * math.sin(turned)) / apart
    return 1000 * torque / (out * way[1] - side * way[0])


def set_at():
    """Degrees from shut at which the key holds the ring as the switch is set: it lies on the stop's flat side, and the neck of the lever leans on its middle."""
    far, half = (D.RING_STOP[0] + D.REST_END) / 2, D.RING_LEVER[1] / 2
    low, high = 0.0, 30.0
    for _ in range(40):
        middle = math.radians((low + high) / 2)
        low, high = ((low + high) / 2, high) if far * math.sin(middle) - half * (1 - math.cos(middle)) < KEY else (low, (low + high) / 2)
    return D.MOUNT_TURN - low


@functools.lru_cache
def switch_turns(count=20_000):
    """Switches set with the key, everything somewhere inside its tolerance and the ring anywhere on its hub: degrees from open at which each says shut as the ring shuts, and open as it opens;
    how many mm past its click a shut ring holds it; and how many mm further than it needs an open one lets it out."""
    luck, by = np.random.default_rng(1), SET_OFF
    off = lambda most: luck.uniform(-most, most, count)
    air = luck.uniform(*RING_AIR, count)
    lies = lambda: air * np.sqrt(luck.uniform(0, 1, count)) * np.cos(luck.uniform(0, 2 * np.pi, count))          # how far the ring lies off towards the switch, or towards the key
    ways, sides = np.arange(-1.0, 22.0, 0.2), np.linspace(-by["lever"], by["lever"], 5)
    table = np.array([[lever(D.MOUNT_TURN - q, 0.0, s) for q in ways] for s in sides])
    beside = off(by["lever"])
    k = np.clip((beside + by["lever"]) / (2 * by["lever"]) * 4, 0, 3.999)
    rows = table[k.astype(int)] * (1 - k % 1)[:, None] + table[k.astype(int) + 1] * (k % 1)[:, None]          # each switch's own lever
    at = lambda q: np.array([np.interp(v, ways, row) for v, row in zip(q, rows)])
    turns = lambda level: np.array([np.interp(-v, -row, ways) for v, row in zip(level, rows)])               # where it comes to that level; it goes in as the ring turns
    per = math.degrees(1 / ((D.RING_STOP[0] + D.REST_END) / 2))
    held = D.MOUNT_TURN - set_at() + (off(by["side"]) + off(by["key"]) + lies()) * per
    level = at(held) - lies() + off(by["slip"])
    now, later, back = lies(), lies(), luck.uniform(*CLICKS_BACK, count)
    return turns(level + now + off(by["click"])), turns(level + back + later), level + now - at(np.full(count, D.MOUNT_SHUTS[0])), at(np.zeros(count)) - level - back - later


def switch_tells():
    """Degrees from shut at which a switch that is set tells the ring shut as it closes, latest and earliest, and open as it opens, earliest and latest: all but one lock in a hundred at either end."""
    shut, opened, *_ = switch_turns()
    return tuple(float(D.MOUNT_TURN - v) for v in (*np.percentile(shut, (99, 1)), *np.percentile(opened, (99, 1))))


def bowed(luck):
    """mm by which a ring that is not flat stands nearer to each head than an even one, on its three pads: bent like a saddle, the way that is softest for it, any way round."""
    way, high = luck.uniform(0, 2 * np.pi, (MOUNTS, 1)), luck.uniform(0, BOWED / 2, (MOUNTS, 1)) * (D.MOUNT_AT / (D.RING_D / 2)) ** 2
    heads, pads = (np.radians(a) for a in (D.MOUNT_STUDS, D.MOUNT_PADS))
    plane = lambda a: np.column_stack([np.ones(3), np.cos(a), np.sin(a)])
    return high * (np.cos(2 * heads + way) - np.cos(2 * pads + way) @ (plane(heads) @ np.linalg.inv(plane(pads))).T)


def by_lot(gives):
    """Mounts with every height somewhere inside its tolerance, all values equally likely, shut by J6 with all it may lose and at any friction with grease. gives = what the ring gives, mm for each N,
    3 x 3. For each: degrees from open at which the lock stops; N at the three heads; mm of air left between the open ring and the heads that go in; mm by which the head that
    is furthest off stands beside the middle of its way."""
    luck = np.random.default_rng(1)
    off = lambda by, *n: luck.uniform(-by, by, n or MOUNTS)
    seated = -off(EXACT) - off(EXACT) / 2 - off(EXACT) + luck.uniform(*GLUE, MOUNTS)            # pockets deeper or wider, holes deeper: the tool sits lower
    washers = D.STUD_WASHER[2] + off(WASHER)
    head = FACE + seated - washers - D.STUD_LONG - luck.uniform(*SHOULDER, MOUNTS)
    pocket, pad, thick, groove = (off(EXACT) for _ in range(4))                                 # their floor's height; the pads'; the ring's; how deep its ramps are
    face = D.FLANGE_WALL - D.PAD_OUT + pocket - pad                                             # the pads' face, at its middle
    asked = _j6()["shut_torque"] * luck.uniform(*arrives(), MOUNTS)
    force = pull(asked, luck.uniform(*RUB, MOUNTS), luck.uniform(*RUB, MOUNTS))
    k, each = np.linalg.inv(gives), luck.normal(0, APART, (MOUNTS, 3)) + bowed(luck)
    take = (force - (each @ k.T).sum(1)) / k.sum()                                              # mm the ring gives before it pulls so hard
    deep = head + D.RING + thick - face - take                                                  # of the ramp where the pad's middle then stands
    stops = D.RAMP_ENDS - (deep - groove) / D.RAMP_RISE
    front = np.minimum(D.FLANGE_WALL + off(EXACT), face + D.RAMP_GROOVE[2] + groove - D.RAMP_RISE * math.degrees(D.PAD[0] / 2 / (D.PAD_AT - D.PAD[1] / 2)))       # an open ring goes no further forward
    air, lies = luck.uniform(*RING_AIR, MOUNTS), luck.uniform(0, 2 * np.pi, MOUNTS)              # and lies against its hub, pushed by its stop
    turned = (off(AROUND) + off(AROUND)) / D.RING_STOP[0] * D.MOUNT_AT
    beside = np.max([np.hypot(air * np.cos(lies - math.radians(a)) + off(AROUND) + off(AROUND), air * np.sin(lies - math.radians(a)) + off(AROUND) + off(AROUND) + turned) for a in D.MOUNT_STUDS], 0)
    return stops, (take[:, None] + each) @ k.T, front - D.RING - thick - head + each.min(1), beside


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
    """N·m: the most that J6 turns the lock ring with, at its limit there and with a gear that loses only 10 %: as it opens, against the open ring's stop."""
    return sizing.STRONG_GEAR * (j6 or _j6())["lock_torque"]


def before_j6():
    """The joint before J6 that gives way first as J6 opens the lock at a holder: N·m at the ring then, its name, whose holder. What is pushed back holds what its motor gives before the gear, or
    more: what the gear loses is on its side then. The arm's weight is left out: at the wrist it asks 0.7 N·m at the most in these poses."""
    root = HERE.parent
    sys.path[:0] = [p for p in (str(root / "sim" / "apps"), str(root / "sim")) if p not in sys.path]
    import tolerance
    import tool_change
    joints, found = sizing.load(root / "arm" / "arm.toml", root / "arm" / "joints.toml")[1], []
    for k, name in list(enumerate(tool_change.TOOLS))[1:]:
        q, after, ways = tool_change.solve(tool_change.waiting(k)), np.eye(4), []
        for i, axis in enumerate(tool_change.ARM.axes):
            ways.append(after[:3, :3] @ axis)
            after = after @ tolerance.about(axis, tool_change.ARM.points[i], q[i])
        found += [(sizing.STRONG_GEAR / sizing.BEST_GEAR * j["torque_limit"] / max(abs(w @ ways[5]), 1e-6), j["name"], name) for j, w in zip(joints[:5], ways)]
    return min(found)


def main() -> int:
    import loads                                            # which reads this file
    sys.stdout.reconfigure(encoding="utf-8")
    arm, _, _ = sizing.load(HERE.parent / "arm" / "arm.toml", HERE.parent / "arm" / "joints.toml")
    j6, far = _j6(), 100.0
    if j6["spec"]["bending_moment"] != KNOCK:
        raise RuntimeError(f"J6's bearing stands {j6['spec']['bending_moment']} N·m, KNOCK says {KNOCK}")
    dry, low, high = pulls()
    os.environ.setdefault("MKL_NUM_THREADS", "4")
    drawn = lock.Ring(), lock.Wall()
    with ThreadPoolExecutor(1) as aside:                    # the elements work outside Python meanwhile
        bent = aside.submit(lock.looked_at, KNOCK, (dry, low, high), *drawn)
        shut, opened, held_in, let_out = switch_turns()
        rows = bent.result()
    even = lambda total: np.full(3, total / 3)
    old, j4, j5 = (1 - CREEPS) * low, *(next(j for j in sizing.load(HERE.parent / "arm" / "arm.toml", HERE.parent / "arm" / "joints.toml")[1] if j["name"] == n) for n in ("J4", "J5"))
    heavy = dict(moment=HOLDS, push=1000 * HOLDS / far)
    quick = 1 + math.radians(sizing.ACCEL_DEG_S2) * (arm["tool_face"]["centre"][0] + far) / 1000 / 9.81       # the arm stretched out, speeding up
    most = lambda heads, **load: max(contacts(heads, roll=a, **load).max() for a in ROUND)
    gives = rows[3]["give"] + np.eye(3) * 3e-5               # as it is drawn to stop; and the wall, the screws and the contacts, 0.003 mm for 100 N (assumed)
    stops, heads, air, beside = by_lot(gives)
    if abs(gives.sum() / 9 / GIVES - 1) > 0.1:
        raise RuntimeError(f"the drawn ring gives {gives.sum() / 9:.3g} mm for each N, GIVES says {GIVES:g}")
    asked, (least, more) = j6["shut_torque"], arrives()
    print(f"J6 is asked for {asked:g} N·m to shut the lock, and {asked * least:.1f} to {asked * more:.1f} arrive: {low:.0f} N at the three heads together (friction {RUB[1]}) to {high:.0f} N ({RUB[0]}); "
          f"{dry:.0f} N once the pads run dry ({DRY[0]})")
    print(f"It turns open from {min(float(opens(pull(asked * share, m, m), m, m)) for share in arrives() for m in RUB):.1f} N·m on, {1000 * min(float(opens(pull(asked * share, m, m), m, m)) for share in arrives() for m in RUB) / D.RING_LEVER[0]:.0f} N at one lever end")
    grown = next(m for m in np.arange(.1, 1, .001) if opens(high, m, m) > least * j6["lock_torque"])
    print(f"J6 opens it, however hard it was shut and with a gear that loses {100 * LOSES:.0f} %, until friction has grown to {grown:.2f}; from there on it takes a hand at the lever ends")
    print(f"The ring gives {np.median((heads @ gives.T).mean(1)):.2f} mm as a rule, and the lock stops at {np.median(stops):.1f} degrees from open, at {np.percentile(stops, 1):.1f} to {np.percentile(stops, 99):.1f} in 98 of 100. "
          f"0.1 mm of any height moves that by {0.1 / D.RAMP_RISE:.1f} degrees")
    print(f"  one tool after the other time, only friction and torque other: within {(high - low) * gives.sum() / 9 / D.RAMP_RISE / 2:.1f} degrees to each side, {math.radians((high - low) * gives.sum() / 9 / D.RAMP_RISE / 2) * D.RING_LEVER[0]:.1f} mm at a lever end")
    c = give()
    print(f"Each of the six contacts, no tool's weight: {contacts(even(low)).min():.0f} to {contacts(even(high)).max():.0f} N, {hertz(contacts(even(high)).max())[0]:.2f} GPa at the most. "
          f"A push of 10 N across, 100 mm out from the tool face, moves the tool in its seat by {1000 * 10 * (c[2, 2] + 2 * far * abs(c[2, 4]) + far ** 2 * c[4, 4]):.1f} µm")
    first, last, soon, late = switch_tells()
    print(f"The switch under the ring, set with a {KEY:g} mm key at {D.MOUNT_TURN - set_at():.1f} degrees from open, tells it shut from {D.MOUNT_TURN - first:.1f} to {D.MOUNT_TURN - last:.1f} on as it shuts, and open from {D.MOUNT_TURN - soon:.1f} to {D.MOUNT_TURN - late:.1f} as it opens")
    print("\nThe ring and the flange's wall by finite elements:")
    for r in rows:
        print(f"  shut at {r['turned']:.0f} with {r['total']:5.0f} N: ring {r['ring']:3.0f} MPa, {r['ring_knock']:3.0f} in the knock of {KNOCK:.0f} N·m; wall {r['wall']:3.0f}, {r['wall_knock']:3.0f}; then a head {r['head']:.0f} N, a ball {r['ball']:.0f}, a pad {r['pad']:.0f}, "
              f"and the tool gapes by {r['gapes']:.2f} mm")
    print("\nWhat a tool may ask, N·m, before the first ball lifts:          tipped alone   twisted alone   twisted, with a tool that tips it by 1.5 and by 3.3 N·m")
    for when, force in (("new, the least pull", low), ("after five years shut", old), ("the pads dry", dry)):
        print(f"  {when:<24} {force:4.0f} N {until_lift(even(force), moment=1.0, push=10.0):32.1f} {room(force):15.1f} {room(force, 1.5):26.1f} {room(force, HOLDS):9.1f}")
    turns = {j["name"]: sizing.STRONG_GEAR * j["torque_limit"] for j in (j6, j5, j4)}
    print("  Against a tool that is stuck somewhere the arm turns with " + ", ".join(f"{j['name']} {j['torque_limit']:g}, at most {turns[j['name']]:.1f}" for j in (j6, j5, j4))
          + f" N·m. Turned back from outside, J6 holds {sizing.STRONG_GEAR / sizing.BEST_GEAR * j6['torque_limit']:.1f} or more")
    (u, gape), ring_way = max((moved(old, HOLDS, way * turns["J6"], a) for a in ROUND for way in (1, -1)), key=lambda x: x[1]), [walks(old, m) for m in RUB]
    print(f"  Past that it is not off: with the heaviest tool, after five years, J6's most opens a ball by {gape:.2f} mm and turns the tool by {abs(math.degrees(u[3])):.2f} degrees")
    print(f"  A twist that swings may walk the ring open from a swing of {min(map(min, ring_way)):.1f} N·m on, or only from {max(map(max, ring_way)):.0f} on: what rubs and how stiff the screws are held decides, and only a test tells")
    free = math.degrees((D.STUD_WAY - D.STUD_HEAD) / 2 / D.MOUNT_AT)
    share = lambda bad: 100 * float(np.mean(bad))
    print("\nOf mounts made as the drawings ask, with shoulder screws and washers of the usual tolerance:")
    bad = 0
    for what, part, most_ in [(f"the lock stops outside {D.MOUNT_SHUTS[0]:g} to {D.MOUNT_SHUTS[1]:g} degrees: another washer", share((stops < D.MOUNT_SHUTS[0]) | (stops > D.MOUNT_SHUTS[1])), 3.0),
                              ("the open ring lies on the heads as they come in: another washer", share(air < 0), 1.0),
                              ("a head does not go through its way, the ring against its stop", share(beside > (D.STUD_WAY - D.STUD_HEAD) / 2), 0.5),
                              (f"a ball lifts before {quick * HOLDS:.1f} N·m, the heaviest tool as the arm speeds up", share(lifts(heads) < quick * HOLDS), 0.1),
                              ("the switch says shut only after the earliest lock is tight", share(shut > D.MOUNT_SHUTS[0]), 0.5),
                              (f"it says shut still as the first head comes free, {free:.1f} degrees from open", share(opened < free), 0.5)]:
        bad += part > most_
        print(f"  {'pass' if part <= most_ else 'FAIL'}  {what:<88} {part:5.2f} %, at most {most_:g} asked")
    air_ = pins_clear()
    bad += air_ < PIN_AIR
    print(f"  {'pass' if air_ >= PIN_AIR else 'FAIL'}  air round the flange's pins in the tool plate, by the drawing    {air_:.2f} mm, at least {PIN_AIR:g} asked")
    print()
    worst = lambda k: max(r[k] for r in rows)
    pad = D.PAD[0] * D.PAD[1] - (4 - math.pi) * D.PAD[2] ** 2 - math.pi / 4 * D.PAD_HEAD[0] ** 2
    neck = 1000 * hardest(j6) / D.RING_LEVER[0] * (D.RING_LEVER[0] - D.RING_D / 2) / (D.RING * D.RING_LEVER[1] ** 2 / 6)
    first_way, first_joint, first_at = before_j6()
    held = 1000 * hardest(j6) / D.REST_END * (D.FLANGE_WALL - (D.RING_STOP[1] + D.FLANGE_WALL) / 2) / ((D.REST_END - D.RING_STOP[0]) * D.RING_STOP[2] ** 2 / 6)
    out = [("a ball lifting: the heaviest tool, held level as the arm speeds up; the least pull", quick * HOLDS, HOLDS * until_lift(even(low), **heavy), "N·m", 1.3),
           ("the same after five years shut, up to 80 degrees warm", quick * HOLDS, HOLDS * until_lift(even((1 - CREEPS) * low), **heavy), "N·m", 1.3),
           ("the same as it is shut, the pads dry", quick * HOLDS, HOLDS * until_lift(even(dry), **heavy), "N·m", 1.0),
           ("a ball lifting: J6 twisting at its drive's limit, its gear losing only 10 %, no tool's weight; the least pull", sizing.STRONG_GEAR * j6["torque_limit"], until_lift(even(low), twist=1.0), "N·m", 1.0),
           ("the same after five years", turns["J6"], room(old), "N·m", 1.0),
           ("J6 twisting with what it is set to, a tool on that tips the mount by 1.5 N·m; after five years", j6["torque_limit"], room(old, 1.5), "N·m", 1.0),
           (f"a tool that asks for {ASKS:g} N·m, its twist and twice its tip; after five years, the worst share of both", ASKS, min(room(old, tip) + 2 * tip for tip in np.linspace(0, ASKS / 2, 11)), "N·m", 1.3),
           ("the same on a metal foot: its four M3 of class 8.8 in the tool plate's inner holes, slipping", ASKS, 4 * loads.preload("M3", "8.8") * loads.FRICTION * D.TOOL_MOTOR[0] / 1000, "N·m", 1.3),
           ("the shut ring creeping open: the ramps' slope against what friction holds, least friction", math.tan(math.radians(D.RAMP_SLOPE)), 2 * RUB[0], "", 2.0),
           (f"opening it by J6, its gear losing {100 * LOSES:.0f} %: shut the hardest, and friction has grown to {RUB[1]} since", float(opens(high, RUB[1], RUB[1])), least * j6["lock_torque"], "N·m", 1.3),
           (f"the same, and {first_joint} giving way under it at the {first_at}'s holder, the first of the other joints", float(opens(high, RUB[1], RUB[1])), first_way, "N·m", 1.3),
           ("the ring at rest, shut the hardest", worst("ring"), RING_YIELD, "MPa", 1.5),
           (f"the ring in the knock, a head pulling {worst('head'):.0f} N", worst("ring_knock"), RING_YIELD, "MPa", 1.3),
           ("the flange's wall at rest", worst("wall"), WALL_YIELD, "MPa", 2.0),
           ("the flange's wall in the knock", worst("wall_knock"), WALL_YIELD, "MPa", 1.3),
           (f"a pad in the knock, with {worst('pad'):.0f} N, 4 parts in 10 of its face bearing", worst("pad") / pad / 0.4, PAD_YIELD, "MPa", 1.0),
           ("a ball and its pin dented for good, heaviest tool, the most pull", dent(most(even(high), **heavy)), DENTS[0], "mm", 1.0),
           (f"the same in the knock, {worst('ball'):.0f} N on one ball", dent(worst("ball") / math.sqrt(2)), DENTS[1], "mm", 1.0),
           (f"a lever's neck, J6 pushing on one alone with all it has, {1000 * hardest(j6) / D.RING_LEVER[0]:.0f} N", neck, RING_YIELD, "MPa", 1.5),
           ("the open ring's stop, bent at its foot by the same", held, WALL_YIELD, "MPa", 1.5)]
    for what, asked_, stands, unit, wanted in out:
        ok = stands / asked_ >= wanted
        bad += not ok
        print(f"  {'pass' if ok else 'FAIL'}  {what:<116} {asked_:6.4g} of {stands:6.4g} {unit:<4} x{stands / asked_:.2f}, x{wanted:g} asked")
    print("\nVerdict:", f"FAIL, {bad}" if bad else f"pass, for tools of up to {HOLDS} N·m")
    return int(bool(bad))


if __name__ == "__main__":
    raise SystemExit(main())
