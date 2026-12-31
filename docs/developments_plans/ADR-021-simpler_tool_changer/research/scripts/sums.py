"""The sums behind the comparison of ways to hold a tool on the arm. Run after wedge_ring.py:  python docs/developments_plans/ADR-021-simpler_tool_changer/research/scripts/sums.py        a minute

Every figure that is assumed stands here with a word on where it comes from. Lengths in mm, forces in N, moments in N m where a name ends in _nm.
"""

import json
import math
import sys
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import wedge_ring as W

REPO = W.REPO
FE = json.loads((W.OUT / "wedge-ring.json").read_text(encoding="utf-8"))["4.6"]

R = 34.0                                    # heads, balls and rollers stand this far from J6's axis
NEED = 4.1                                  # N m, the heaviest tool with what it holds at the arm's top acceleration (docs/mechanics.md)
KNOCK = 42.0                                # N m, all that J6's bearing stands
ARRIVES = (6 / 7, 9 / 7)                    # J6's torque limit is set in the motor: its gear loses 40 % at the worst and 10 % at the best (the project's own figure)
ASKED, OPEN_LIMIT = 7.5, 16.0               # N m asked of J6 to shut; the most it may use at a holder
SLOPE = 4.0
RISE = FE["rise"]                           # mm a degree
STAR = lambda e1, e2, n1=.3, n2=.3: 1 / ((1 - n1 ** 2) / e1 + (1 - n2 ** 2) / e2)
STEEL_STEEL, STEEL_ALU = STAR(206e3, 206e3), STAR(206e3, 71.7e3, .3, .33)
Y7075, Y45, Y4140 = 450.0, 340.0, 715.0     # MPa: 7075-T651 plate of 6 to 12.5 mm at the least (Smiths Metal's sheet for L95); C45 normalised (Saarstahl's sheet); 4140 at 28 to 32 HRC (PCBWay's page)
rho = math.atan
tan = lambda deg: math.tan(math.radians(deg))


def pull(torque_nm, mu, slope=SLOPE):
    """All three heads together. The ring slides on the heads (flat) and on the rollers (up the ramp): T = F r (tan(slope + rho) + mu)."""
    return 1000 * torque_nm / (R * (math.tan(math.radians(slope) + rho(mu)) + mu))


def back(force, mu, slope=SLOPE):
    """N m that turn it open again: T = F r (tan(rho - slope) + mu). Above zero: it holds by itself."""
    return force * R * (math.tan(rho(mu) - math.radians(slope)) + mu) / 1000


def lift(pulls):
    """N m at which the first ball comes off, whichever way the tool is tipped. The balls' push follows from balance alone."""
    h, b = np.array([W.spot(a) for a in W.HEADS]), np.array([W.spot(a) for a in W.BALLS])
    balls = np.c_[np.ones(3), b].T
    rest = np.linalg.solve(balls, np.array([pulls.sum(), *(h.T @ pulls)]))
    tip = np.linalg.solve(balls, np.array([[0, 0], [1000, 0], [0, 1000]]))         # what 1 N m does to each ball, about either axis
    return float((rest / np.hypot(tip[:, 0], tip[:, 1])).min())


def line(force, long, radius, star):
    return math.sqrt(force / long * star / (math.pi * radius))


def point(force, radius, star=STEEL_STEEL):
    return (6 * force * star ** 2 / (math.pi ** 3 * radius ** 2)) ** (1 / 3)


def heading(text):
    print(f"\n== {text}")


heading("1. What J6's torque becomes on the wedge")
print("friction      N per N m    holds shut by itself, times    open / shut torque")
for mu in (.04, .08, .12, .15, .20, .30):
    f = pull(1, mu)
    print(f"  {mu:.2f}       {f:6.1f}          {2 * mu / tan(SLOPE):5.2f}                    {back(f, mu):.2f}")
low, high = pull(ASKED * ARRIVES[0], .15), pull(ASKED * ARRIVES[1], .08)
dry = pull(ASKED * ARRIVES[0], .30)
print(f"asked {ASKED} N m, {ASKED * ARRIVES[0]:.1f} to {ASKED * ARRIVES[1]:.1f} arrive: {low:.0f} N (friction 0.15) to {high:.0f} N (0.08); quite dry (0.30) {dry:.0f} N")
even = np.ones(3) / 3
for name, f in (("least", low), ("most", high), ("dry", dry), ("today, 428 N at the least", 428.0)):
    print(f"  {name:<26} {f:5.0f} N: a ball lifts from {lift(f * even):5.1f} N m, x{lift(f * even) / NEED:.2f} of the {NEED} needed")
shut = [back(pull(ASKED * a, mu), mu) for a in ARRIVES for mu in (.08, .15)]
print(f"turns open from {min(shut):.1f} N m at the least = {min(shut) * 1000 / 55:.0f} N at one lever end; today 5.0 to 7.3 N m = 90 to 133 N")
worst = [(a, back(pull(ASKED * ARRIVES[1], .08), a)) for a in (.08, .12, .15, .20)]
print("opening after the hardest shutting, if friction has grown meanwhile to " + ", ".join(f"{a:.2f}: {t:.1f} N m (x{OPEN_LIMIT * ARRIVES[0] / t:.2f})" for a, t in worst))
for slope in (3, 5):
    print(f"  with ramps of {slope} degrees: {pull(ASKED * ARRIVES[0], .15, slope):.0f} to {pull(ASKED * ARRIVES[1], .08, slope):.0f} N, holds itself x{.16 / tan(slope):.2f} at 0.08 and x{.08 / tan(slope):.2f} at 0.04, "
          f"{R * tan(slope) * math.radians(1):.4f} mm a degree")

heading("2. Heights to 0.1 mm: where does J6 stop, and is it even all round? 200,000 mounts drawn by lot")
rng = np.random.default_rng(1)
N = 200_000
u = lambda half: rng.uniform(-half, half, N)
common = rng.uniform(0, .25, N) + u(.1) + u(.1) + u(.1) + u(.1) + u(.1) + u(.1)      # shoulder's length +0.25/0; washer, wall, gap; ring, ramps, rollers' slots
asked = ASKED * rng.uniform(*ARRIVES, N)
mu = rng.uniform(.08, .16, N)
force = 1000 * asked / (R * (np.tan(math.radians(SLOPE) + np.arctan(mu)) + mu))
each = rng.normal(0, .028, (N, 3))          # between the three places: one bag of screws and washers, one clamping for slots and for ramps (assumed)
for name, modulus in (("7075", W.ALU), ("steel", W.STEEL)):
    c = np.array(FE["at"]["21"]["compliance"]) * W.STEEL / modulus + np.eye(3) * 3e-5      # and the wall, the screws and the contacts: 0.003 mm for 100 N
    k = np.linalg.inv(c)
    take = (force[:, None] - (each @ k.T).sum(1, keepdims=True)) / k.sum()
    p = (take + each) @ k.T
    stop = 21 + (take[:, 0] - np.median(take[:, 0]) + common - .125) / RISE                # the drawing puts the middle at 21 degrees
    ok = (stop > 12) & (stop < 29.5)
    some = rng.integers(0, N, 4000)
    lifts = np.array([lift(q) for q in np.clip(p[some], 0, None)])
    print(f"  {name:<5}: J6 stops at {np.percentile(stop, 1):.0f} to {np.percentile(stop, 99):.0f} degrees in 98 of 100, within 12 to 29.5 in {100 * ok.mean():.1f} %; the ring gives {np.median(take[:, 0]):.2f} mm; "
          f"heads {np.percentile(p.min(1), 1):.0f} to {np.percentile(p.max(1), 99):.0f} N; a ball lifts from {np.percentile(lifts, 1):.1f} N m (1 in 100), {np.median(lifts):.1f} in the middle")
    print(f"         one place 0.1 mm off its neighbours: {abs(k @ np.array([.1, 0, 0]) - (k @ np.array([.1, 0, 0])).sum() * k.sum(1) / k.sum()).max():.0f} N more or less there")

soft = (np.array(FE["at"]["21"]["compliance"]) * W.STEEL / W.ALU + np.eye(3) * 3e-5).sum() / 9        # mm the ring gives for each N of all three heads together
ends = [f * soft / RISE for f in (low, high)]
print(f"  the same tool again, only friction and torque other: J6 stops within {(ends[1] - ends[0]) / 2:.1f} degrees to each side = {(ends[1] - ends[0]) / 2 * math.radians(1) * 49.5:.1f} mm at a lever end; the studs leave 2.3")
# ring open: a rest of the flange stops it by a lever's neck, 45 mm out. Do all three heads go through their ways?
way = lambda by, *n: rng.uniform(-by, by, n or N)
air, lies = rng.uniform(.1, .3, N), rng.uniform(0, math.tau, N)         # ring on its hub, pushed against it by the stop
turned = (way(.15) + way(.15)) / 45 * R                                 # rest and neck, 0.15 each, as a way along the circle
far = np.array([np.hypot(air * np.cos(lies - math.radians(a)) + way(.1) + way(.1) + way(.05), air * np.sin(lies - math.radians(a)) + way(.1) + way(.1) + way(.05) + turned) for a in W.HEADS])
print(f"  ring open against its stop: a head stands {np.median(far.max(0)):.2f} mm off the middle of its way as a rule, {np.percentile(far.max(0), 99.9):.2f} in one of 1000; 0.75 is free. Too much in {100 * (far.max(0) > .75).mean():.3f} %")
# the switch: its lever runs down a flank of 1.8 mm between 12 and 3 degrees from open; slid on its bridge until it clicks, with a 6 mm key between the open ring's stop and the lever's neck: that holds the ring at 7.2 degrees
flank = (28.5 - W.BORE / 2) / 9                                         # mm a degree
at = 7.2 + (way(.15) + way(.10) + .3 * np.cos(rng.uniform(0, math.tau, N)) * rng.uniform(.3, 1, N) + .3 * np.cos(rng.uniform(0, math.tau, N)) * rng.uniform(.3, 1, N)) / flank      # rest, neck and key; slip; the ring on its hub as it is set and as it is used
opens = at - rng.uniform(.15, .45, N) / flank                           # what it comes back until it clicks open
print(f"  the switch, set once with a 6 mm key, at 7.2 degrees: says shut at {np.percentile(at, .5):.1f} to {np.percentile(at, 99.5):.1f}, open at {np.percentile(opens, .5):.1f} to {np.percentile(opens, 99.5):.1f} degrees from open in 99 of 100. "
      f"It has from 1.5, where the first head could come free, to 12, the earliest stop: outside that {100 * ((opens < 1.5) | (at > 12)).mean():.2f} %")

heading("3. The ring (finite elements, wedge_ring.py), three angles, worst of all")
for name, y in (("7075", Y7075), ("steel", Y45)):
    calm = max(v[f"{name} 1230"]["mpa"] for v in FE["at"].values())
    hard = max(v[f"{name} {t}"]["knock_mpa"] for v in FE["at"].values() for t in (400, 1000, 1230))
    heads = max(max(v[f"{name} {t}"]["knock"]) for v in FE["at"].values() for t in (400, 1000, 1230))
    balls = max(max(v[f"{name} {t}"]["balls"]) for v in FE["at"].values() for t in (400, 1000, 1230))
    rolls = max(max(v[f"{name} {t}"]["knock_rollers"]) for v in FE["at"].values() for t in (400, 1000, 1230))
    gape = max(v[f"{name} {t}"]["lift"] for v in FE["at"].values() for t in (1000, 1230))
    print(f"  {name:<5} {FE['cm3'] * (2.81 if name == '7075' else 7.85):.0f} g: at rest {calm:.0f} MPa x{y / calm:.1f}, in the {KNOCK:.0f} N m knock {hard:.0f} MPa x{y / hard:.2f} of {y:.0f}; a head {heads:.0f} N, a ball {balls:.0f} N, a roller {rolls:.0f} N; the tool gapes {gape:.2f} mm")
    if name == "steel":
        print(f"        the same in 4140 at 28 to 32 HRC: x{Y4140 / hard:.2f}")
    keep = dict(calm=calm, hard=hard, heads=heads, balls=balls, rolls=rolls) if name == "7075" else keep

heading("4. Where things touch in the wedge ring")
m4 = 8500                                   # what the project counts for an M4 of class 12.9
seat = math.pi / 4 * (81 - 4.3 ** 2)
print(f"  roller 4 x 10 on the 7075 ramp: {line(440, 9.8, 2, STEEL_ALU):.0f} MPa at rest (440 N), {line(keep['rolls'], 9.8, 2, STEEL_ALU):.0f} in the knock; it yields under the skin from {1.79 * Y7075:.0f}")
print(f"  the same roller in its slot of 6061: {line(440, 9.8, 2, STEEL_ALU):.0f} and {line(keep['rolls'], 9.8, 2, STEEL_ALU):.0f} MPa; a dent spreads until 800 MPa carry it: {(keep['rolls'] / 9.8 / 800) ** 2 / 16 * 1000:.1f} micrometres")
head = math.pi / 4 * (81 - 5.8 ** 2) * .72
print(f"  a head on the ring's back: {420 / head:.0f} MPa at rest, {keep['heads'] / head:.0f} in the knock")
print(f"  a ball on each of its two rollers: the project's own sum has 3.6 GPa at 115 N, so {3.6 * (1230 / 3 / math.sqrt(2) / 115) ** (1 / 3):.1f} GPa at the most pull, {3.6 * (keep['balls'] / math.sqrt(2) / 115) ** (1 / 3):.1f} in the knock (limit 4.2 for no dent at all)")
print(f"  shoulder screw M4: 1875 N from tightening + {keep['heads']:.0f} of some {m4} N; on the tool plate through a washer {(1875 + keep['heads']) / seat:.0f} of 386 MPa, x{386 / ((1875 + keep['heads']) / seat):.0f} (today, on its narrow shoulder, 265 to 350: x1.1)")

ledge = math.pi / 4 * (5 ** 2 - 4.3 ** 2)
print(f"  its shoulder of 5 on that washer's hole of 4.3: {ledge:.1f} mm2, {1875 / ledge:.0f} MPa from tightening, {(1875 + keep['heads']) / ledge:.0f} in the knock. A washer of 300 HV has some 960 (ISO 18265, from memory), x{960 / ((1875 + keep['heads']) / ledge):.1f}; one of 200 HV some 640, x{640 / ((1875 + keep['heads']) / ledge):.1f}")

heading("5. Wear by Archard, V = K F s / H, 20,000 changes")
s = 20_000 * 2 * 9 * RISE / math.sin(math.radians(SLOPE)) * 1       # the last 9 degrees or so of each way are under load
for what, k, hard in (("no coat, greased", 3e-5, 1700.0), ("no coat, badly greased", 3e-4, 1700.0)):
    print(f"  {what:<23} (K {k:g}): {k * 250 * s / hard / (9.8 * 9 * R * math.radians(1)) * 1000:6.1f} micrometres; it shifts J6's stop by {k * 250 * s / hard / (9.8 * 9 * R * math.radians(1)) / RISE:.2f} degrees")
for what, k, hard in (("greased", 3e-6, 4000.0), ("badly greased", 1e-4, 4000.0), ("dry", 3e-4, 4000.0)):
    print(f"  ramp's hard skin, {what:<14} (K {k:g}): {k * 250 * s / hard / (9.8 * 9 * R * math.radians(1)) * 1000:6.1f} micrometres of some 30 to 50, over {s / 1000:.0f} m at 250 N; it shifts J6's stop by {k * 250 * s / hard / (9.8 * 9 * R * math.radians(1)) / RISE:.2f} degrees")

heading("6. The other ways")
f = 460.0
print(f"  slimmed (springs stay, a flat place instead of the latch): friction holds {f * R * .16 / 1000:.1f} N m at 0.08 = {f * R * .16 / 55:.0f} N at a lever end")
n, rb, rim = 6, 22.0, 40.0                  # ball lock: six balls on a collar of 44, the plates' rim at 40 (assumed)
d = np.array([rim + rb * math.cos(math.tau * i / n) for i in range(n)])
axial = 1000 * KNOCK * d.max() / (d ** 2).sum()
normal = axial / math.sin(math.radians(45))
print(f"  ball lock, six balls of 8 on a circle of 44: in the knock {axial:.0f} N along the axis on one ball, {normal:.0f} N on its cone: {point(normal, 4) / 1000:.1f} GPa. A cone of 30 HRC takes some {1.1 * 1.6 * Y4140 / 1000:.1f} before it dents, one of 60 HRC 4.2")
fn = 410 / math.cos(math.radians(45))
rx, ry = 5.0, 1 / (1 / 5 - 1 / 5.25)        # ring in front: ball studs of 10 in a track of radius 5.25
kk, ee, rr = (ry / rx) ** (2 / math.pi), 1 + .5968 / (ry / rx), 1 / (1 / rx + 1 / ry)
for name, load in (("at rest", fn), ("in the knock", 823 / math.cos(math.radians(45)))):
    dy = 2 * (6 * kk ** 2 * ee * load * rr / (math.pi * 2 * STEEL_STEEL)) ** (1 / 3)
    print(f"  ring in front, ball stud of 10 in its track, {name}: {load:.0f} N, {1.5 * load / (math.pi / 4 * dy * dy / kk) / 1000:.1f} GPa; steel of 30 HRC yields from {1.6 * Y4140 / 1000:.1f}")
print(f"  ball lock whose cam pulls as hard as the wedge ring at its least, halves meeting on a ring of 70: gapes from {low * 35 / 1000:.1f} N m, x{low * 35 / 1000 / NEED:.1f}")
print(f"  wedge slide, pushed home with 100 N, 60 wide: gapes from {100 / (math.tan(math.radians(2.86) + rho(.15)) + .15) * 30 / 1000:.1f} N m, x{100 / (math.tan(math.radians(2.86) + rho(.15)) + .15) * 30 / 1000 / NEED:.1f}")
for push in (100, 380):
    print(f"  wedge slide, 1 : 20, pushed home with {push} N: about {push / (math.tan(math.radians(2.86) + rho(.15)) + .15):.0f} N of clamping; it opens again from {push * (math.tan(rho(.15) - math.radians(2.86)) + .15) / (math.tan(math.radians(2.86) + rho(.15)) + .15):.0f} N pushed the other way, "
          f"and the knock pushes with {1000 * KNOCK / 100:.0f} N at a tool of 100 mm")
print(f"  magnets, 200 N at a rim of 34/2: {200 * 17 / 1000:.1f} N m, less than the {NEED} needed")

heading("7. What length and weight at the wrist cost")
sys.path[:0] = [str(REPO / "arm"), str(REPO / "CAD")]
import sizing
_, joints, masses = sizing.load(REPO / "arm/arm.toml", REPO / "arm/joints.toml")
base = {r["name"]: r for r in sizing.check(joints, masses)}
def wrist(longer=0.0, grams=0.0):
    out = [(n, m, [c[0] + longer, *c[1:]] if n == "payload" else list(c), j) for n, m, c, j in masses]
    out.append(("more", grams / 1000, [643.2 - 10 + longer / 2, 0.0, 191.0], 5))
    rows = {r["name"]: r for r in sizing.check(joints, out)}
    return rows["J2"]["drive"], rows["J5"]["drive"]
j2, j5 = wrist()
print(f"  as drawn: J2 {j2:.1f} of {base['J2']['rated']:.0f} N m, J5 {j5:.1f} of {base['J5']['rated']:.1f}")
for name, mm, g in (("1 mm longer", 1, 0), ("100 g more", 0, 100), ("slimmed today", 0, -2), ("wedge ring", .8, -20), ("ring in front", 5, 20), ("ball lock", 4, 60), ("wedge slide", 2, 0), ("30 mm and 260 g in the place of our 22.3 and 230, with a plate of ours of 10 mm, 70 g", 17.7, 100)):
    a, b = wrist(mm, g)
    print(f"  {name:<34} {mm:+5.1f} mm {g:+5.0f} g: J2 {a - j2:+.2f} N m to {a:.1f} ({100 * a / base['J2']['rated']:.0f} %), J5 {b - j5:+.2f} to {b:.1f}")

heading("8. Weight of the mount without its boards, g")
now = dict(flange=82.4, ring=56.4, bridge=.8, stops=2.9, rollers=13.2, springs=2.4, washers=1.2, switch=1.2, plate=52, balls=6.3, shoulders=9)
new = dict(flange=82.4 + 2, ring=FE["cm3"] * 2.81, rollers=13.2 + 3 * .99, magnets=.9, switch=1.2, screws=.6, plate=52, balls=6.3, shoulders=9, washers=.9)
print(f"  today {sum(now.values()):.0f}, wedge ring {sum(new.values()):.0f}")

heading("9. Cost in US$, on JLC's prices of 2026-12-31 (docs/developments_plans/ADR-018-v3/shop-prices)")
# Read there, one piece: tool flange 115.27 in the class 0.02, 66.87 at 0.05, 55.73 at medium; tool plate 45.55, 38.15 each at two; holder's plate 59.41, 49.86 each at three; post 33.53, 24.59 each at four;
# foot 19.52, 14.88 each at three. The class multiplies the cutting: medium 1, 0.10 1.1, 0.05 1.3, 0.02 2.5
CLASS = {"medium": 1.0, "0.10": 1.1, "0.05": 1.3, "0.02": 2.5}
def shop(minutes, of):
    """A line through the five: 15 for metal and handling, and the cutting: 10 and 0.45 for each of our simulated minutes. It meets them within a third."""
    return 15 + CLASS[of] * (10 + .45 * minutes)
for name, minutes, of, asked in (("tool flange", 69, "0.02", 115.27), ("tool flange", 69, "0.05", 66.87), ("tool plate", 21, "0.05", 45.55), ("holder's plate", 18, "0.05", 59.41), ("holder's foot", 2, "medium", 19.52)):
    print(f"  the line against the shop: {name} at {of}: {shop(minutes, of):5.0f}, asked {asked:.0f}")
BLOCK, SPECIAL = 22, 110                     # contact block; a hard steel ring by special order: blank, milling, skin (assumed, JLC does not take it). The slimmed one: 46, JLC's figure for the ring in 45# steel, and 10 for blackening
arm = {
    "today": dict(flange=115, ring=SPECIAL, bridge=20, small=12, block=BLOCK),
    "slimmed": dict(flange=shop(66, "0.02"), ring=46 + 10, bridge=20, small=11, block=BLOCK),
    "wedge ring": dict(flange=shop(55, "0.02"), ring=shop(30, "0.10") + 20, small=7, block=BLOCK),               # 20: 7075 and the hard coat (assumed)
    "ring in front": dict(flange=shop(33, "0.02"), ring=SPECIAL, small=8, block=BLOCK),
    "ball lock": dict(flange=shop(60, "0.02"), cam=shop(40, "0.05") + 40, small=8, block=BLOCK),
    "wedge slide": dict(flange=shop(45, "0.02"), small=8, block=BLOCK),
}
tool = {"today": 38 + 3 + 10, "slimmed": 38 + 3 + 10, "wedge ring": 38 + 3 + 10, "ring in front": 34 + 6 + 10, "ball lock": 40 + 45 + 3 + 10, "wedge slide": 43 + 3 + 10}       # plate, balls and screws, pad board; 45: a hard race (assumed)
for name in arm:
    a = sum(arm[name].values())
    print(f"  {name:<14} arm's half {a:4.0f} ({', '.join(f'{k} {v:.0f}' for k, v in arm[name].items())}), a tool's half {tool[name]:3.0f}, with three tools {a + 3 * tool[name]:4.0f}")
print(f"  if J6's own seat no longer asked 0.02 of the flange: today {shop(69, '0.05') - 115:+.0f} only if hub and bay ask no more either; wedge ring {shop(55, '0.05') - shop(55, '0.02'):+.0f}")
print(f"  a tool's place on the bench: plate 50, two posts {2 * 24.59:.0f}, foot 15: {49.86 + 2 * 24.59 + 14.88:.0f}, the same in every way; three of them {3 * (49.86 + 2 * 24.59 + 14.88):.0f}")

heading("10. Under the ramps: a glued roller (section 4), a bump of the flange's own 6061, or a pad of POM")
bump = STAR(69e3, 71.7e3, .33, .33)
print(f"  bump 8 x 10 with a curve of R30: {line(440, 9.8, 30, bump):.0f} MPa at rest, {line(keep['rolls'], 9.8, 30, bump):.0f} in the knock; it yields under the skin from {1.79 * 275:.0f}")
for what, k in (("greased", 3e-5), ("badly greased", 3e-4)):
    off = (k * 250 * s / 1050 / (2 / 3 * math.sqrt(8 * 30) * 9.8)) ** (2 / 3)          # a curve that is worn flat: V = 2/3 w h L with w = sqrt(8 R h); 6061 has some 1,050 MPa of hardness
    print(f"    worn after 20,000 changes, {what}: {off:.2f} mm, J6 turns {off / RISE:.1f} degrees further")
PAD, THICK = 7 * 10 - (4 - math.pi) * 1.6 ** 2 - math.pi / 4 * 4.2 ** 2, 3.2          # mm2, with corners as round as its pocket's, less the recess for the head of its M2; mm, of which 0.8 stand out
POM = {20: (3000, 1530, 1300), 50: (2280, 980, 940), 80: (1560, 810, 760)}             # MPa after 36 seconds, 1,000 hours and 5 years: read off figure 8 of Celanese's product manual for Hostaform, grade C 9021
print(f"  pad of POM 7 x 10: {440 / PAD:.1f} MPa at rest, {keep['rolls'] / PAD:.0f} in the knock; POM yields from 54 at 60 degrees, 45 at 80, and may carry 7.5 for a year at 0.5 % of squeeze, 14 at 1 % (the same manual, figures 3 and 7)")
ring = 3 * soft * (4.6 / 5) ** 3                             # mm the ring gives at a place for each N there; as proposed it is 5.0 thick
sinks = 0.0
for warm, (first, *later) in POM.items():
    lost = [[100 * (1 - (ring + THICK / (first * PAD * bears)) / (ring + THICK / (e * PAD * bears))) for e in later] for bears in (1, .4)]
    sinks = max(sinks, *lost[0], *lost[1])
    print(f"    at {warm} degrees the pull sinks by {lost[0][0]:.0f} % in 1,000 hours and {lost[0][1]:.0f} % in 5 years; if only 4 in 10 of the pad bear, by {lost[1][0]:.0f} and {lost[1][1]:.0f} %")
for what, k in (("on a hard coat, taken as ten times rougher work than smooth steel", 1.3e-5), ("and ten times worse again", 1.3e-4)):         # mm3 / (N m); on smooth steel some 1.3e-6, from memory
    off = k * 250 * s / 1000 / PAD
    print(f"    worn after 20,000 dry changes, {what}: {off:.2f} mm, J6 turns {off / RISE:.1f} degrees further")
for ramp, head in ((.15, .15), (.20, .10), (.35, .15)):      # greased as everywhere; dry POM as a rule; the most a dealer names for it, 0.35
    grip = lambda t: 1000 * t / (R * (math.tan(math.radians(SLOPE) + rho(ramp)) + head))
    least, most = grip(ASKED * ARRIVES[0]), grip(ASKED * ARRIVES[1])
    turn = most * R * (math.tan(rho(ramp) - math.radians(SLOPE)) + head) / 1000
    print(f"    friction {ramp:.2f} on the pads, {head:.2f} under the heads: {least:.0f} N at the least, a ball lifts from {lift(least * even):.1f} N m, after years in the heat from {lift(least * even) * (1 - sinks / 100):.1f}; J6 opens the hardest shut with {turn:.1f} of {OPEN_LIMIT * ARRIVES[0]:.1f}")
soft_ring = (71.7e3 / 2700) ** (1 / 3) * 5
print(f"  the ring itself of POM: {71.7e3 / 2700:.0f} times softer, so {soft_ring:.0f} mm thick to pull alike, and after 1,000 hours it pulls {100 * 1530 / 3000:.0f} % as hard at 20 degrees, {100 * 980 / 2280:.0f} % at 50. At 5 mm: 291 MPa in the knock")
