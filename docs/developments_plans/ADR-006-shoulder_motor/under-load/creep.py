"""One shoulder joint by itself under 44 N·m: does it start, creep and stand still without jerking?

Run:  python docs/developments_plans/ADR-006-shoulder_motor/under-load/creep.py              all of it, a minute or two
      ... creep.py loops      are the drive's loops steady at all, with the position taken from the output's encoder or from the motor's
      ... creep.py others     the same for all six joints
      ... creep.py creep      0.02 to 5 degrees/s, up and down: how far the target runs ahead, how far the tool jumps
      ... creep.py hold       what it does after it has stopped
      ... creep.py step       what the motor holds with if the move ends with a small step down
      ... creep.py brake      how far the arm sinks as the brake opens
      ... creep.py swing      moves at 5, 20 and 50 degrees/s: does it swing by itself, and how far the target runs ahead
      ... creep.py hobby      the same joint driven as a hobby servo is, without an integrator
      ... creep.py picture    creeping.png
The joint is in joint.c (LuGre friction, gear spring, the drive's loops as in EYOU's papers); it is compiled here with ziglang from the repository's Python.
"""
import ctypes
import math
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
DEG = math.pi / 180
REACH = 720.0                   # mm from the shoulder's axis to the tool: flange 643, middle of the 2 kg 713, a part in the gripper 735
ROTOR = 1.401                   # kg·m2 at the output, EYOU's sheet
LOAD, WEIGHT = 2.44, 44.2       # stretched out with 2 kg on the flange: poses.py
HZ27 = 27.0


class Joint(ctypes.Structure):
    _fields_ = [(n, ctypes.c_double) for n in ("jm jl k1 k2 k3 t1 t2 damp weight f0 share stick vs creep fv pv fl error cog kp kv ti ff most least side brake start noise lag plastic").split()]


# friction as three kinds of joint would have it; N·m at the output. Where from: poses.py, LEVELS. The sealed unit's 32 is what Harmonic Drive gives for breaking loose, so with `stick` on top it sticks a third
# more here than any that is published
FRICTION = {
    "bare gear": dict(f0=2.2, share=.05, fv=2.3),
    "like HD's own joint": dict(f0=23.0, share=.0, fv=5.0),
    "sealed unit at its most": dict(f0=32.0, share=.05, fv=5.0),
}


def joint(kind="like HD's own joint", bandwidth=HZ27, ratio=1.0, **changed):
    """The joint as shipped but for what is changed. bandwidth: what the drive believes its speed loop has, Hz; ratio: load over rotor inertia as the drive is told (0x200F, 1 as shipped)."""
    v = dict(jm=ROTOR, jl=LOAD, k1=16e3 * .85, k2=25e3 * .85, k3=29e3 * .85, t1=7.0, t2=25.0, damp=6.0, weight=WEIGHT, stick=1.32, vs=4.1 / 101, creep=1.0 * DEG / 101, pv=.55, fl=1.5, error=0.0, cog=0.9,
             kp=48.0, kv=2 * math.pi * bandwidth * ROTOR * (1 + ratio), ti=.021, ff=0.0, most=66 / .7, least=33 / .7, side=1.0, brake=0.0, start=WEIGHT, noise=1.0, lag=0.0, plastic=.7)
    v |= FRICTION[kind]
    v |= changed
    return Joint(**v)


def library():
    source, made = HERE / "joint.c", REPO / "out" / "under-load" / "joint.dll"
    made.parent.mkdir(parents=True, exist_ok=True)
    if not made.exists() or made.stat().st_mtime < source.stat().st_mtime:
        subprocess.run([sys.executable, "-m", "ziglang", "cc", "-O2", "-shared", "-o", str(made), str(source)], check=True)
    lib = ctypes.CDLL(str(made))
    lib.run.restype = ctypes.c_double
    lib.run.argtypes = [ctypes.POINTER(Joint), ctypes.POINTER(ctypes.c_double), ctypes.c_int, ctypes.c_double, ctypes.c_double, ctypes.c_int, ctypes.POINTER(ctypes.c_float)]
    return lib


LIB = library()
STEP, EVERY = 12.5e-6, 80       # s; one row a millisecond


def run(j, profile, seconds):
    """Rows of target, output, motor (degrees), motor's torque, friction, torque in the gear (N·m), one a millisecond; and when a lag fault came."""
    p = (ctypes.c_double * (2 * len(profile)))(*[x for t, a in profile for x in (t, a * DEG)])
    out = np.zeros((int(seconds / STEP) // EVERY + 2, 6), np.float32)
    fault = LIB.run(ctypes.byref(j), p, len(profile), seconds, STEP, EVERY, out.ctypes.data_as(ctypes.POINTER(ctypes.c_float)))
    rows = out[: int(seconds / STEP + .5) // EVERY].astype(float)
    rows[:, :3] /= DEG
    return rows, fault


def many(jobs):
    with ThreadPoolExecutor(12) as pool:
        return list(pool.map(lambda a: run(*a), jobs))


# ---------------------------------------------------------------- are the loops steady

def poles(kp, bandwidth, side, jl, stiff=24e3, damp=6.0, ratio=1.0, ti=.021, rotor=ROTOR):
    """The slowest-dying oscillation of the loops without any friction: (its damping, 1 = none left over, below 0 = grows; its frequency in Hz)."""
    jm, kv = rotor, 2 * math.pi * bandwidth * rotor * (1 + ratio)
    # states: pm vm pl vl  speed filter  integrator  torque filter  torque
    a = np.zeros((8, 8))
    a[0, 1] = 1
    a[1, [0, 1, 2, 3, 7]] = -stiff / jm, -damp / jm, stiff / jm, damp / jm, 1 / jm
    a[2, 3] = 1
    a[3, [0, 1, 2, 3]] = stiff / jl, damp / jl, -stiff / jl, -damp / jl
    f, c = 2 * math.pi * 800, 2 * math.pi * 1200
    a[4, [1, 4]] = f, -f
    seen = 2 if side else 0
    a[5, seen], a[5, 4] = -kp * kv / ti, -kv / ti
    a[6, seen], a[6, 4], a[6, 5], a[6, 6] = -f * kp * kv, -f * kv, f, -f
    a[7, 6], a[7, 7] = c, -c
    w = np.linalg.eigvals(a)
    w = w[np.abs(w.imag) > 1e-3]
    if not len(w):
        return 1.0, 0.0
    d = -w.real / np.abs(w)
    k = int(np.argmin(d))
    return float(d[k]), float(abs(w[k].imag) / 2 / math.pi)


def loops():
    print("Are the loops steady without any friction? Damping of the weakest oscillation (below 0 it grows, 0.1 rings, 0.3 and more is calm) and its frequency")
    for name, jl in (("stretched, 2 kg in the gripper", 2.93), ("stretched, 2 kg on the flange", 2.44), ("stretched, bare", 1.42), ("folded up", .4)):
        print(f"  {name} ({jl} kg·m2 of load on {ROTOR} of rotor)")
        for side in (1, 0):
            row = []
            for kp, hz in ((20, 27), (30, 27), (48, 15), (48, 27), (48, 40), (48, 60), (100, 27), (100, 60)):
                d, f = poles(kp, hz, side, jl)
                row.append(f"{kp}/s,{hz} Hz: {d:5.2f} at {f:4.1f}")
            print(f"    position from the {'output' if side else 'motor '}   " + "   ".join(row))
    print("  the highest position gain that stays calm (damping 0.1) on the output's encoder, by speed loop: " + ", ".join(
        f"{hz} Hz: {max([k for k in range(5, 200) if poles(k, hz, 1, 2.44)[0] >= .1], default=0)}/s" for hz in (10, 15, 20, 27, 40, 60)))
    print("  the same with half the gear's stiffness of the sheet: " + ", ".join(f"{hz} Hz: {max([k for k in range(5, 200) if poles(k, hz, 1, 2.44, 12e3)[0] >= .1], default=0)}/s" for hz in (10, 15, 20, 27, 40, 60)))


def others():
    """The same sum for all six joints, stretched out, each by itself, with its rotor and its gear's stiffness from EYOU's sheet."""
    import poses
    print("\nAll six joints, position from the output's encoder, stretched out, each by itself: damping of the weakest swing at the gains as shipped (48/s) and at 30, 20 and 10/s, and its frequency; elbow bent by 90 degrees as well")
    for name, kg in (("2 kg on the flange", 2.0), ("bare arm", 0.0)):
        m, d, joints = poses.build(kg)
        for i, j in enumerate(joints):
            s = j["spec"]
            cells = []
            for q in (np.zeros(6), np.array([0, 0, 90.0, 0, 0, 0]), np.array([0, 0, 0, 0, 90.0, 0])):
                jl, k, jm = poses.inertia(m, d, q, i), s["stiffness"], s["rotor_inertia"]
                got = [poles(kp, 27, 1, jl, stiff=k, damp=.024 * math.sqrt(k * jl), rotor=jm) for kp in (48, 30, 20, 10)]
                cells.append(f"{jl:5.2f} kg·m2: " + " ".join(f"{a:5.2f}" for a, _ in got) + f" at {got[0][1]:3.0f} Hz")
            print(f"  {name:19} {j['name']}  " + "   ".join(cells))


# ---------------------------------------------------------------- creeping

def there_and_back(speed, far=None, rest=4.0):
    """Down a little and rest, so that friction holds the arm from below; then up at `speed`, rest, down at `speed`, rest. Degrees over seconds, and when each part begins."""
    far = far or max(speed * 6.0, .25)
    way = [(0, 0), (.5, 0), (1.0, -.5), (1.0 + rest, -.5)]
    marks = {"up": way[-1][0]}
    way.append((way[-1][0] + far / speed, -.5 + far))
    marks["up ends"] = way[-1][0]
    way.append((way[-1][0] + rest, -.5 + far))
    marks["down"] = way[-1][0]
    way.append((way[-1][0] + far / speed, -.5))
    marks["down ends"] = way[-1][0]
    way.append((way[-1][0] + rest, -.5))
    return way, marks, way[-1][0]


def measure(rows, marks, speed, part):
    """What one creep did: (target ahead when the tool first moves 0.01 mm, the most it is ahead, jump beyond the even course, ripple once it runs), degrees; and after how long it moved."""
    a, b = int(marks[part] * 1000), int(marks[f"{part} ends"] * 1000)
    sign = 1 if part == "up" else -1
    target, tool = sign * rows[a:b, 0], sign * rows[a:b, 1]
    first = tool[0]
    moved = np.argmax(tool > first + .01 / REACH / DEG)
    ahead = target - tool
    even = np.median(ahead[len(ahead) // 2:])                   # what it lags once it runs evenly
    jump = max(0.0, even - ahead[moved:].min()) if moved else 0.0
    late = ahead[len(ahead) // 2:]
    return ahead[moved], ahead.max(), jump, late.max() - late.min(), moved / 1000


SPEEDS = (.02, .05, .1, .2, .5, 1.0, 2.0, 5.0)
MM = REACH * DEG                # mm at the tool for a degree


SETTINGS = {"position from the output's encoder, 48/s: 0x221A = 2 and the gains as shipped": dict(side=1.0),
            "position from the output's encoder, 20/s, feed forward on": dict(side=1.0, kp=20.0, ff=1.0),
            "position from the motor's encoder, 48/s: all as shipped": dict(side=0.0)}


def creep():
    print(f"Creeping under {WEIGHT} N·m, speed loop as shipped (27 Hz, 21 ms). mm at the tool, {REACH:.0f} mm from the axis (1 degree = {MM:.1f} mm)")
    print("  'ahead': the target when the tool has moved 0.01 mm. 'most': the most it is ahead at all. 'jump': how far the tool springs past its even course. 'ripple': top to bottom once it runs")
    for words, setting in SETTINGS.items():
        for kind in FRICTION:
            print(f"\n  {words}; friction: {kind}")
            print("   deg/s  tool mm/s | up: after s, ahead, most, jump, ripple          | down: after s, ahead, most, jump, ripple")
            plans = [there_and_back(s) for s in SPEEDS]
            for s, (rows, _), (_, marks, _) in zip(SPEEDS, many([(joint(kind, **setting), p, t) for p, _, t in plans]), plans):
                cells = []
                for part in ("up", "down"):
                    f, most, jump, ripple, after = measure(rows, marks, s, part)
                    cells.append(f"{after:6.2f} s  {f * MM:5.3f}  {most * MM:5.2f}  {jump * MM:6.3f}  {ripple * MM:6.3f}")
                print(f"   {s:5.2f}  {s * MM:8.2f} | " + "  | ".join(cells))


def sweep():
    """The same with everything that is not known moved about, one at a time and in the worst mix."""
    print("\nWhat moves it: 0.05, 0.2 and 2 degrees/s, up, position from the output's encoder, friction like HD's own joint. The most the target is ahead / jump / ripple, mm")
    base = dict(kind="like HD's own joint")
    cases = [("as shipped", {}), ("position gain 20/s", dict(kp=20.0)), ("position gain 100/s", dict(kp=100.0)), ("speed loop 15 Hz", dict(bandwidth=15.0)), ("speed loop 60 Hz", dict(bandwidth=60.0)),
             ("speed loop's integral 10 ms", dict(ti=.010)), ("speed loop's integral 50 ms", dict(ti=.050)), ("the drive told the true load, 1.7 rotors", dict(ratio=1.74)),
             ("static friction as large as sliding", dict(stick=1.0)), ("static friction twice the sliding", dict(stick=2.0)),
             ("Stribeck speed a quarter", dict(vs=1.0 / 101)), ("Stribeck speed 2.5 times", dict(vs=10 / 101)), ("breaks loose after 0.1° of the motor", dict(creep=.1 * DEG / 101)), ("breaks loose after 5° of the motor", dict(creep=5 * DEG / 101)),
             ("output bearing and seal 5 N·m", dict(fl=5.0)), ("friction that creeps under vibration (plain LuGre)", dict(plastic=0.0)), ("friction that is a spring up to 90 %", dict(plastic=.9)), ("gear error 60 arc seconds, top to bottom", dict(error=30 / 3600 * DEG)), ("sealed unit at its most", dict(kind="sealed unit at its most")),
             ("sealed at its most, static twice the sliding, 50 ms: does not start", dict(kind="sealed unit at its most", stick=2.0, ti=.050)), ("sliding friction 46 N·m, static 1.5 times, 50 ms, the motor's peak allowed", dict(kind="sealed unit at its most", f0=46.0, stick=1.5, ti=.050, most=2.55 * 101)),
             ("speed feed forward on", dict(ff=1.0))]
    speeds = (.05, .2, 2.0)
    plans = [there_and_back(s) for s in speeds]
    jobs = [(joint(**(base | c)), p, t) for _, c in cases for p, _, t in plans]
    done = many(jobs)
    for n, (name, _) in enumerate(cases):
        cells = []
        for m, s in enumerate(speeds):
            rows, _ = done[n * len(speeds) + m]
            f, most, jump, ripple, after = measure(rows, plans[m][1], s, "up")
            cells.append(f"{most * MM:5.2f} / {jump * MM:5.2f} / {ripple * MM:5.3f}")
        print(f"  {name:74}" + "   ".join(cells))


# ---------------------------------------------------------------- standing still

def hold():
    print("\nStanding still for 60 s after a move down / after a move up: how far the tool wanders in the last 50 s, mm top to bottom; and what the motor holds with at the end, N·m at the output")
    cases = [("48/s, as shipped", {}), ("20/s, feed forward on", dict(kp=20.0, ff=1.0)), ("static friction twice the sliding", dict(stick=2.0)), ("encoder noise 3 counts", dict(noise=3.0)), ("no encoder noise at all", dict(noise=0.0)), ("friction as plain LuGre", dict(plastic=0.0)), ("integral 10 ms, not 21", dict(ti=.010)), ("100/s, 60 Hz", dict(kp=100.0, bandwidth=60.0))]
    for side in (1.0, 0.0):
        for kind in FRICTION:
            print(f"  position from the {'output' if side else 'motor'}'s encoder; friction: {kind}")
            for name, change in cases:
                j = joint(kind, side=side, **change)
                cells = []
                for way in ([(0, 0), (.5, 0), (1.5, -1.0), (62, -1.0)], [(0, 0), (.5, 0), (1.5, 1.0), (62, 1.0)]):
                    rows, _ = run(j, way, 62.0)
                    late = rows[12000:, 1]
                    stuck = " (never came up)" if abs(rows[-1, 0] - rows[-1, 1]) > .5 else ""
                    cells.append(f"{(late.max() - late.min()) * MM:6.3f}, {rows[-1000:, 3].mean():4.0f} N·m{stuck}")
                print(f"    {name:36} " + "  /  ".join(cells))


def step():
    """The friction carries a part of the arm if the last way was down."""
    ways = {"up 1°": [(0, 0), (.5, 0), (1.5, 1), (900, 1)]} | {f"up {1 + d}°, down {d}°": [(0, 0), (.5, 0), (1.5, 1 + d), (2, 1 + d), (3, 1), (900, 1)] for d in (.1, .3, .6)}
    settings = {"20/s, feed forward on, output's encoder": dict(kp=20.0, ff=1.0, side=1.0), "the same, encoder noise 3 counts": dict(kp=20.0, ff=1.0, side=1.0, noise=3.0), "all as shipped, motor's encoder": dict(side=0.0)}
    print("\nA quarter of an hour after the move, friction like HD's own joint: what the motor holds with, N·m at the output (it gives 86 for good), and how far the tool is off its place, mm")
    for words, weight, jl in (("2 kg on the flange", 44.2, 2.44), ("2 kg in the gripper", 50.0, 2.93)):
        for name, change in settings.items():
            done = many([(joint(weight=weight, jl=jl, start=weight, **change), way, 900.0) for way in ways.values()])
            print(f"  {words:20} {name:40} " + "   ".join(f"{way}: {rows[-1000:, 3].mean():3.0f}, {(rows[-1000:, 1].mean() - 1) * MM:6.3f}" for way, (rows, _) in zip(ways, done)))


# ---------------------------------------------------------------- the brake opens

def brake():
    print("\nThe brake opens with the drive on and the arm stretched out: how far the tool sinks, mm, and for how long. The drive's torque starts from nothing, or from what gravity asks (0x252B or 0x60B2)")
    for name, weight, jl in (("bare arm", 30.2, 1.42), ("2 kg on the flange", 44.2, 2.44), ("2 kg in the gripper", 50.0, 2.93)):
        for kind in FRICTION:
            cells = []
            for words, change in (("from nothing", dict(start=0.0)), ("from nothing, integral 50 ms", dict(start=0.0, ti=.05)), ("from nothing, 33 N·m limit", dict(start=0.0, most=33 / .7)), ("told the weight to 20 %", dict(start=.8 * weight))):
                j = joint(kind, weight=weight, jl=jl, brake=.2, **change)
                rows, fault = run(j, [(0, 0), (4, 0)], 4.0)
                low = rows[:, 1].min()
                there = np.flatnonzero((rows[:, 1] > .1 * low) & (np.arange(len(rows)) > rows[:, 1].argmin()))
                back = f"back after {there[0] / 1000 - .2:.1f} s" if len(there) and low * MM < -.05 else "stays there" if low * MM < -.05 else "nothing to see"
                cells.append(f"{words}: {-low * MM:4.1f} mm ({-low:.2f}°), {back}")
            print(f"  {name:22} {kind:24} " + "   ".join(cells))


# ---------------------------------------------------------------- real moves: does the arm swing by itself

def swing():
    """A move of 25 degrees up and one down at 5, 20 and 50 degrees/s with 150 degrees/s2, under 2 kg, stretched out."""
    print("\nMoves of 25° at 5, 20 and 50°/s, stretched out with 2 kg: tool's swing top to bottom in the even part / in the half second after the stop, mm; lag: the furthest the target is ahead, degrees (the joint gives up at 2.5); gear: the torque in it, N·m (EYOU: 102 as it starts and stops)")
    cases = [("output, as shipped: 48/s", dict(side=1.0)), ("output, 48/s, feed forward on", dict(side=1.0, ff=1.0)), ("output, 30/s, feed forward on", dict(side=1.0, kp=30.0, ff=1.0)), ("output, 20/s", dict(side=1.0, kp=20.0)),
             ("output, 20/s, feed forward on", dict(side=1.0, kp=20.0, ff=1.0)), ("output, 15/s, feed forward on", dict(side=1.0, kp=15.0, ff=1.0)), ("motor, as shipped: 48/s", dict(side=0.0)), ("motor, 48/s, feed forward on", dict(side=0.0, ff=1.0))]
    for kind in FRICTION:
        for jl, weight, load in ((LOAD, WEIGHT, "2 kg on the flange"), (1.42, 30.2, "bare arm")):
            print(f"  friction: {kind}; {load}")
            for name, change in cases:
                cells = []
                for v in (5.0, 20.0, 50.0):
                    ramp, far = v / 150, 25.0
                    even = far / v - ramp
                    way = [(0, 0), (.5, 0)]
                    for sign, t0, a0 in ((1, .5, 0.0), (-1, .5 + 2 * ramp + even + 1.0, far)):
                        for k in range(1, 9):
                            way.append((t0 + ramp * k / 8, a0 + sign * .5 * 150 * (ramp * k / 8) ** 2))
                        for k in range(0, 9):
                            s = ramp * k / 8
                            way.append((t0 + ramp + even + s, a0 + sign * (.5 * v * ramp + v * even + v * s - 75 * s * s)))
                        way.append((t0 + 2 * ramp + even + 1.0, a0 + sign * far))
                    way = sorted(dict(way).items())
                    rows, _ = run(joint(kind, jl=jl, weight=weight, **change), way, way[-1][0])
                    worst, after = 0.0, 0.0
                    for t0 in (.5, 1.5 + 2 * ramp + even):
                        a, b = int((t0 + ramp + .4 * even) * 1000), int((t0 + ramp + even) * 1000)
                        off = rows[a:b, 1] - rows[a:b, 0]
                        off = off - np.polyval(np.polyfit(np.arange(len(off)), off, 1), np.arange(len(off)))
                        worst = max(worst, off.max() - off.min())
                        e = int((t0 + 2 * ramp + even) * 1000)
                        after = max(after, np.ptp(rows[e + 500:e + 1000, 1]))
                    lag = np.abs(rows[:, 0] - rows[:, 1]).max()
                    cells.append(f"{v:2.0f}°/s: {worst * MM:5.2f} / {after * MM:5.2f}, lag {lag:4.2f}, gear {rows[:, 5].min():4.0f} to {rows[:, 5].max():3.0f}")
                print(f"    {name:34} " + "   ".join(cells))


# ---------------------------------------------------------------- the hint's little robot

def hobby():
    print("\nThe same joint with a drive as in a hobby servo: torque in proportion to how far it is off, and no integrator (LeRobot sets the SO-101's servos to P 16, I 0, D 32)")
    print("  full torque is reached so many degrees off  ->  the target runs ahead by so much before a joint with friction F and weight W starts, in shares of its full torque: (W + F) x that angle")
    for full in (10.0, 15.0, 22.5):
        print(f"  full torque at {full:4.1f}° off: " + ", ".join(f"W+F = {100 * s:.0f} %: {s * full:4.1f}°" for s in (.2, .3, .5, .7)))
    j = joint("like HD's own joint")
    print(f"  ours: the position loop asks for speed, the speed loop's integrator then pushes harder and harder: {48 * j.kv:.0f} N·m for each radian off at once, that is {48 * j.kv * DEG:.0f} N·m a degree, and the same again every 21 ms")


def picture():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ink, soft, grid, blue, orange = "#191919", "#666666", "#e4e4e4", "#257de0", "#f47230"
    plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "Arial", "DejaVu Sans"], "font.size": 10})
    fig, (left, right) = plt.subplots(1, 2, figsize=(12, 4.6), gridspec_kw=dict(wspace=.24))
    calm = dict(kp=20.0, ff=1.0)
    speed = .05
    way, marks, total = there_and_back(speed, .25)
    rows, _ = run(joint(**calm), way, total)
    a, b = int((marks["up"] - .4) * 1000), int((marks["up"] + 3) * 1000)
    t, start = np.arange(a, b) / 1000 - marks["up"], rows[a, 0]
    left.plot(t, (rows[a:b, 0] - start) * MM, color=soft, lw=2, solid_capstyle="round")
    left.plot(t, (rows[a:b, 1] - start) * MM, color=blue, lw=2, solid_capstyle="round")
    left.annotate("target", (2.2, 2.2 * speed * MM), (1.55, 1.62), color=ink, arrowprops=dict(arrowstyle="-", color=soft, lw=.8))
    left.annotate("tool: moves after 0.1 s,\n0.2 mm behind at the most", (1.5, 1.5 * speed * MM - .04), (1.55, .45), color=ink, arrowprops=dict(arrowstyle="-", color=soft, lw=.8))
    left.set_title(f"Starting to creep upwards, {speed * MM:.1f} mm a second at the tool", loc="left", fontsize=11, color=ink)
    left.set_xlabel("seconds after the target starts", color=soft)
    left.set_ylabel("mm at the tool", color=soft)
    for change, colour in ((dict(), orange), (calm, blue)):
        way = [(0, 0), (.5, 0), (3.5, -15.0), (4.5, -15.0)]
        rows, _ = run(joint(**change), way, 4.5)
        a, b = 1800, 2800
        off = (rows[a:b, 1] - rows[a:b, 0]) * MM
        right.plot(np.arange(b - a) / 1000, off - off.mean(), color=colour, lw=2, solid_capstyle="round")
    right.set_ylim(-4.4, 4.9)
    right.set_xlim(0, 1.0)
    right.annotate("gain as shipped, 48 a second", (.10, 4.25), color=ink, va="center")
    right.plot([.045, .085], [4.25, 4.25], color=orange, lw=2)
    right.annotate("20 a second, with feed forward", (.62, 4.25), color=ink, va="center")
    right.plot([.565, .605], [4.25, 4.25], color=blue, lw=2)
    right.set_title("Going down at 5°/s: how far the tool swings about its way", loc="left", fontsize=11, color=ink)
    right.set_xlabel("seconds", color=soft)
    right.set_ylabel("mm at the tool", color=soft)
    for ax in (left, right):
        ax.grid(axis="y", color=grid, lw=1)
        ax.set_axisbelow(True)
        for s in ("top", "right", "left"):
            ax.spines[s].set_visible(False)
        ax.spines["bottom"].set_color("#bdbdbd")
        ax.tick_params(colors=soft, length=0)
    fig.suptitle("The shoulder joint by itself, simulated: stretched out with 2 kg, position from the output's encoder, friction like Harmonic Drive's own joint", x=.065, ha="left", fontsize=12, color=ink)
    fig.subplots_adjust(left=.065, right=.985, top=.84, bottom=.13)
    fig.savefig(HERE / "creeping.png", dpi=110)
    print("written: creeping.png")


JOBS = {"loops": loops, "others": others, "creep": creep, "sweep": sweep, "hold": hold, "step": step, "brake": brake, "swing": swing, "hobby": hobby, "picture": picture}

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    for name in sys.argv[1:] or JOBS:
        JOBS[name]()
