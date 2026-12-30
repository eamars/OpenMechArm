"""One joint led by a hand: does it start, follow and stop, and at which push?

Run from the repository's root:  python .../hand_guiding/lead.py              all of it, a quarter of a minute
                                 ... lead.py feel       the target stands still: what the encoders' difference and the motor's torque say of a push
                                 ... lead.py push       a push that rises slowly, holds and lets go, for J2 and J5, with friction a third lower and higher
                                 ... lead.py follow     a hand that leads the tool 150 mm
                                 ... lead.py rest       nobody pushes, and the tool is 0.3 kg heavier than thought; or somebody leaned on it as it learned its rest
                                 ... lead.py errors     how far the two encoders may disagree by themselves
                                 ... lead.py calm       does it swing, with everything that is not known moved about
                                 ... lead.py line       room on the CAN line for the encoders' difference
                                 ... lead.py picture    push.png

The joint is the one of ADR-006, under-load (joint.c, creep.py), with two things put in: a hand that pushes the load, and a target that gives way to it. The drive stays in its position mode, with the
position from the output's encoder, 20 a second and feed forward, as that page asks. The law, every 2 ms, with what the joint said two cycles before:
    felt    the arm's weight by sum, less the torque that winds up the gear (the two encoders' difference, 0x2776, times the gear's stiffness), less what that came to at rest with nobody pushing, two thirds of the
            dead band at the most: so an arm on which somebody leaned meanwhile does not run off once they let go
    speed   felt, smoothed twice, less a dead band, divided by a drag; at the big joints also a small direct part of what the smoothing takes out, which calms the load's swing on the gear
    target  goes on by speed x 2 ms
"""
import ctypes
import math
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = next(p for p in (*HERE.parents, Path.cwd()) if (p / "arm" / "arm.toml").exists())
BEFORE = REPO / "docs/developments_plans/ADR-006-shoulder_motor/under-load"
sys.path[:0] = [str(HERE), str(BEFORE), str(REPO / "arm")]
import creep  # noqa: E402
import push as arm  # noqa: E402

MADE = (REPO if REPO in HERE.parents else HERE) / "out" / "hand-guiding"
COUNT = 2 * math.pi / 2 ** 19           # rad, one step of the output's encoder
ARCMIN = math.radians(1 / 60)
SLOW = .15                              # m/s at the tool: the most with a person near (docs/safety.md)

NEW = "lever hand_k hand_d extra dead drag smooth direct fastest late learns leans stiff place".split()


class Led(creep.Joint):
    _fields_ = [(n, ctypes.c_double) for n in NEW]


def swap(text, old, new):
    assert text.count(old) == 1, f"joint.c no longer has this once: {old}"
    return text.replace(old, new)


def library():
    c = (BEFORE / "joint.c").read_text(encoding="utf-8")
    c = swap(c, "} joint_t;", """
    double lever;                   // m from the axis to the hand
    double hand_k, hand_d;          // the hand as a spring and a damper between where it wants to be and where the tool is, N/m, N s/m. 0: the profile is its push, in N
    double extra;                   // N m on the load that the arm does not know of
    double dead, drag, smooth, direct, fastest;     // the law: N m; N m s/rad; s (twice); N m s/rad (0: none); rad/s
    double late;                    // cycles between the encoders' reading and the target made from it
    double learns;                  // s: until then it only learns what it feels at rest. 0: it does not, and takes the weight by sum for true
    double leans;                   // N with which somebody leans on it meanwhile
    double stiff;                   // the gear's stiffness as the law believes it, in shares of the true one
    double place;                   // rad: where on the gear's own error the joint stands at the start
} joint_t;

static double torque_of(const joint_t *j, double wound) {
    double a = fabs(wound), x1 = j->t1 / j->k1, x2 = x1 + (j->t2 - j->t1) / j->k2;
    double g = a < x1 ? j->k1 * a : a < x2 ? j->t1 + j->k2 * (a - x1) : j->t2 + j->k3 * (a - x2);
    return wound < 0 ? -g : g;
}""")
    c = swap(c, "    double fault = -1;", """    double fault = -1;
    double said[16] = {0}, felt = 0, once = 0, twice = 0, at_rest = 0, goal = 0, wish = 0, wish_old = 0, hand = 0;
    int cycles = 0, learnt = 0;""")
    c = swap(c, "                target_new = rounded(want, COUNTS);", """                wish_old = cycles ? wish : want; wish = want;
                seed = seed * 1664525u + 1013904223u;
                memmove(said + 1, said, 15 * sizeof(double));
                said[0] = rounded(pm, COUNTS) - rounded(pl + j->noise * ((double) seed / 4294967296.0 * 2 - 1) * TURN / COUNTS, COUNTS);
                felt = j->weight - j->stiff * torque_of(j, said[cycles < (int) j->late ? cycles : (int) j->late]);
                if (t < j->learns) { if (t > j->learns / 2) at_rest += (felt - at_rest) / ++learnt; }
                else {
                    double most = j->dead * 2 / 3;
                    felt -= at_rest > most ? most : at_rest < -most ? -most : at_rest;
                    once += (felt - once) * 0.002 / j->smooth;
                    twice += (once - twice) * 0.002 / j->smooth;
                    double over = twice > j->dead ? twice - j->dead : twice < -j->dead ? twice + j->dead : 0;
                    double speed = over / j->drag + (j->direct > 0 ? (felt - once) / j->direct : 0);
                    goal += (speed > j->fastest ? j->fastest : speed < -j->fastest ? -j->fastest : speed) * 0.002;
                }
                cycles++;
                target_new = rounded(goal, COUNTS);""")
    c = swap(c, "j->error * sin(2 * turned)", "j->error * sin(2 * turned + j->place)")
    c = swap(c, "        vl += (g - j->weight - bearing) / j->jl * dt;", """        hand = t < j->learns ? j->leans : j->hand_k > 0 ? j->hand_k * (wish - pl) * j->lever + j->hand_d * ((wish - wish_old) / 0.002 - vl) * j->lever : wish;
        vl += (g - j->weight - bearing + hand * j->lever - j->extra) / j->jl * dt;""")
    c = swap(c, "float *r = out + 6 * rows++;", "float *r = out + 8 * rows++;")
    c = swap(c, "r[5] = (float) g;", "r[5] = (float) g; r[6] = (float) hand; r[7] = (float) twice;")
    source, made = MADE / "lead.c", MADE / "lead.dll"
    if not made.exists() or source.read_text(encoding="utf-8") != c:
        MADE.mkdir(parents=True, exist_ok=True)
        subprocess.run([sys.executable, "-m", "ziglang", "cc", "-O2", "-shared", "-o", str(made), "-x", "c", "-"], input=c.encode(), check=True)
        source.write_text(c, encoding="utf-8")
    lib = ctypes.CDLL(str(made))
    lib.run.restype = ctypes.c_double
    lib.run.argtypes = [ctypes.POINTER(Led), ctypes.POINTER(ctypes.c_double), ctypes.c_int, ctypes.c_double, ctypes.c_double, ctypes.c_int, ctypes.POINTER(ctypes.c_float)]
    return lib


LIB = library()

# J2 and J5 with the gripper on, 450 mm out, tool straight down (push.py, part 3). The hand's own mass, 1 kg, turns with them. Friction: sim/heat.py, FRICTION. The gears' stiffness is Harmonic Drive's
# for the size (catalogue, table 87-1), less 8 and 2 %, as EYOU gives 23,000 and 6,000 N·m/rad. error: what Harmonic Drive allows its gears, 1 and 1.5 arc minutes top to bottom (table 86-1). What J5 has
# of its own is J2's in the ratio of their friction, or of their motors
JOINTS = {
    "J2": dict(jl=1.20 + 1.0 * .45 ** 2, weight=25.9, k1=16e3 * .92, k2=25e3 * .92, k3=29e3 * .92, damp=6.0, lever=.45, error=.5 * ARCMIN, smooth=.08, direct=400.0),
    "J5": dict(jm=.3747, jl=.018 + 1.0 * .151 ** 2, weight=0.0, k1=4.7e3 * .98, k2=6.1e3 * .98, k3=7.1e3 * .98, t1=2.0, t2=6.9, damp=.4, fv=.96, cog=.26, most=10 / .7, least=10 / .7, lever=.151,
               error=.75 * ARCMIN, smooth=.06, direct=0.0),
}
for name, model in (("J2", "PHU20H-90-101"), ("J5", "PHU14H-70-101")):
    JOINTS[name] |= dict(f0=arm.heat.FRICTION[model], fl=arm.LAW[model]["behind"], dead=arm.LAW[model]["dead"], drag=arm.LAW[model]["drag"])
FRICTIONS = (("a third lower", 2 / 3), ("as thought", 1.0), ("a third higher", 4 / 3))
HAND = dict(hand_k=500.0, hand_d=20.0)  # a hand that holds on: N/m, N s/m (assumed)


def joint(name, friction=1.0, bandwidth=creep.HZ27, **changed):
    v = dict(kp=20.0, ff=1.0, side=1.0, hand_k=0.0, hand_d=0.0, extra=0.0, late=2.0, learns=1.0, leans=0.0, stiff=1.0, place=0.0) | JOINTS[name] | changed
    v["f0"] *= friction
    v.setdefault("fastest", SLOW / v["lever"])
    v.setdefault("start", v["weight"])
    new = {k: v.pop(k) for k in NEW}
    base = creep.joint(bandwidth=bandwidth, **v)
    base.kv *= base.jm / creep.ROTOR    # the drive's speed loop is as fast on the smaller motor
    return Led(*[getattr(base, n) for n, _ in creep.Joint._fields_], *[new[n] for n in NEW])


STEP, EVERY = 12.5e-6, 80               # s; one row a millisecond


def run(j, profile, seconds):
    """Rows, one a millisecond: target, output, motor (degrees), the motor's torque, friction, torque in the gear (N·m), the hand's push (N), what the law feels (N·m). profile: the push in N, or where the hand wants to be, in m."""
    scale = 1.0 if j.hand_k == 0 else 1 / j.lever
    p = (ctypes.c_double * (2 * len(profile)))(*[x for t, a in profile for x in (t, a * scale)])
    out = np.zeros((int(seconds / STEP) // EVERY + 2, 8), np.float32)
    LIB.run(ctypes.byref(j), p, len(profile), seconds, STEP, EVERY, out.ctypes.data_as(ctypes.POINTER(ctypes.c_float)))
    rows = out[: int(seconds / STEP + .5) // EVERY].astype(float)
    rows[:, :3] = np.degrees(rows[:, :3])
    return rows


def many(jobs):
    with ThreadPoolExecutor(6) as pool:
        return list(pool.map(lambda a: run(*a), jobs))


def tool(j, rows):
    """mm the tool has gone, along its circle."""
    return np.radians(rows[:, 1]) * j.lever * 1000


def begins(way, rows):
    """N at the hand when the tool has gone half a millimetre."""
    return rows[np.argmax(np.abs(way - way[1000]) > .5), 6]


# ---------------------------------------------------------------- what a push does while the target stands still

def feel():
    print("The target stands still and a hand pushes: what the two encoders' difference says, and what the motor gives, which is what its current shows")
    way = [(0, 0), (1, 0), (6, 20), (11, 0), (16, -20), (21, 0), (22, 0)]
    for name in JOINTS:
        j = joint(name, fastest=0.0, error=0.0)
        rows = run(j, way, 22.0)
        print(f"  {name}: push, N   difference says, N   motor, N·m at the output")
        for t in (.99, 2.0, 3.5, 6.0, 8.5, 11.0, 13.5, 16.0, 21.0):
            r = rows[int(t * 1000)]
            print(f"      {r[6]:6.1f}   {r[7] / j.lever:14.1f}   {r[3]:14.1f}")


# ---------------------------------------------------------------- it starts, follows and stops

def slowly(top, up=3.0, hold=2.0, after=2.0):
    return [(0, 0), (1.0, 0), (1.0 + up, top), (1.0 + up + hold, top), (1.05 + up + hold, 0), (1.05 + up + hold + after, 0)], 1.05 + up + hold + after


def push():
    print("\nA push that rises to 20 N in 3 s, holds for 2 s and lets go")
    way, total = slowly(20.0)
    jobs = [(joint(name, friction=k), way, total) for name in JOINTS for _, k in FRICTIONS]
    done = many(jobs)
    for n, (name, words) in enumerate((name, w) for name in JOINTS for w, _ in FRICTIONS):
        j, rows = jobs[n][0], done[n]
        mm = tool(j, rows)
        end = 6050
        stands = np.argmax(np.abs(mm[end:] - mm[-1]) < .5)
        print(f"  {name}, friction {words:14}: starts at {begins(mm, rows):4.1f} N; at 20 N the tool goes {(mm[6000] - mm[5000]):3.0f} mm/s; let go, it goes on {mm[-1] - mm[end]:4.1f} mm and stands after {stands / 1000:.2f} s")


def led(far=.15, takes=2.5, rest=1.5):
    """Where a hand wants to be that leads the tool `far` m in `takes` s and stays there."""
    s = np.linspace(0, 1, 41)
    way = far * (10 * s ** 3 - 15 * s ** 4 + 6 * s ** 5)
    return [(0, 0), (1.2, 0)] + [(1.2 + takes * a, b) for a, b in zip(s[1:], way[1:])] + [(1.2 + takes + rest, far)], 1.2 + takes + rest


def follow():
    print("\nA hand that holds on leads the tool 150 mm in 2.5 s, then stays: the push as it starts / at the most / on the way, where the tool goes some 100 mm/s")
    way, total = led()
    cases = [(f"friction {w}", dict(friction=k)) for w, k in FRICTIONS] + [("tool 0.3 kg heavier", None), ("gear without error", dict(error=0.0)), ("friction behind the gear twice as large", dict(fl=2.0))]
    jobs, words = [], []
    for name, own in JOINTS.items():
        for w, change in cases:
            change = dict(extra=.3 * 9.81 * own["lever"]) if change is None else dict(fl=2 * own["fl"]) if "fl" in change else change
            jobs.append((joint(name, **HAND, **change), way, total))
            words.append(f"{name}, {w}")
    for w, (j, _, _), rows in zip(words, jobs, many(jobs)):
        mm = tool(j, rows)
        print(f"  {w:46}: {begins(mm, rows):4.1f} / {rows[:, 6].max():4.1f} / {rows[2100:2900, 6].mean():4.1f} N at {(mm[2900] - mm[2100]) / .8:3.0f} mm/s")


# ---------------------------------------------------------------- does it stay where it is left

def rest():
    print("\nNobody pushes for 30 s: how far the tool goes by itself, mm")
    for name, own in JOINTS.items():
        heavy = .3 * 9.81 * own["lever"]
        lean = [(0, 0), (30, 0)]
        for words, change in (("the tool as thought", dict()), ("the tool 0.3 kg heavier than thought, and the arm learned its rest", dict(extra=heavy)), ("the same, and it did not learn", dict(extra=heavy, learns=0.0)),
                              ("1 kg heavier, and it learned", dict(extra=heavy / .3)), ("1 kg heavier, and it did not learn", dict(extra=heavy / .3, learns=0.0)), ("somebody leaned on it with 5 N as it learned", dict(leans=5.0)), ("with 15 N", dict(leans=15.0))):
            j = joint(name, **change)
            rows = run(j, lean, 30.0)
            mm = tool(j, rows)
            first = 1000 if j.learns else 0
            print(f"  {name}, {words:68}: {mm[-1] - mm[first]:7.1f} mm, at most {np.abs(mm[first + 1200:] - mm[first + 200:-1000]).max():5.0f} mm/s")


def errors():
    print("\nHow far the two encoders may disagree by themselves, twice a turn of the motor, up and down from the mean in steps of 1/524288 turn (12 steps are half an arc minute). The worst of four places to start from:")
    print("  a push that grows slowly: it first moves at / keeps going from; led by a hand at some 100 mm/s: the most; let go: how far it goes by itself after the first 0.4 s")
    slow, total = [(0, 0), (1, 0), (13, 36), (13.05, 0), (16, 0)], 16.0
    way, takes = led()
    for name in JOINTS:
        for steps in (0, 3, 6, 12, 18, 24):
            jobs = [job for place in range(4) for own in (dict(error=steps * COUNT, place=place * math.pi / 2),) for job in ((joint(name, **own), slow, total), (joint(name, **own, **HAND), way, takes))]
            done, found = many(jobs), []
            for (j, _, _), one, two in zip(jobs[::2], done[::2], done[1::2]):
                mm = tool(j, one)
                stands = np.flatnonzero(np.convolve(np.gradient(mm, .001), np.ones(100) / 100, "same")[1000:12900] < 3)
                found.append((begins(mm, one), one[1000 + stands[-1], 6], two[:, 6].max(), abs(mm[-1] - mm[13450])))
            first, keeps, most, after = np.max(found, axis=0)
            print(f"  {name}, {steps:2} steps: {min(f[0] for f in found):4.1f} to {first:4.1f} N / {keeps:4.1f} N; {most:4.1f} N; {after:4.1f} mm")


# ---------------------------------------------------------------- does it swing

def calm():
    print("\nDoes it swing? The tool's speed top to bottom, mm/s, without a gear error at a push of 14 N, and in brackets led by a firm hand (1000 N/m) with the gear's error. Up to some 40 is the gear's error, felt as a roughness")
    shared = [("as taken", {}), ("speed loop 15 Hz", dict(bandwidth=15.0)), ("speed loop 40 Hz", dict(bandwidth=40.0)), ("6 ms from encoder to target, not 4", dict(late=3.0)), ("10 ms", dict(late=5.0)), ("gear 20 % softer than believed", dict(stiff=1.2)), ("position gain 48/s, as shipped", dict(kp=48.0))]
    own = {"J2": [("folded up, 0.5 kg·m2", dict(jl=.5)), ("stretched out with 2 kg, 2.6 kg·m2", dict(jl=2.6)), ("no direct part", dict(direct=0.0)), ("no direct part, 2.6 kg·m2", dict(direct=0.0, jl=2.6))],
           "J5": [("the gripper alone, no hand's mass", dict(jl=.018)), ("0.1 kg·m2", dict(jl=.1)), ("2 kg in the gripper and a heavy hand, 0.2 kg·m2", dict(jl=.2)), ("smoothed half as much", dict(smooth=.03))]}
    slow, total = slowly(14.0)
    way, takes = led()
    for name in JOINTS:
        cases = shared + own[name]
        jobs = [job for _, c in cases for job in ((joint(name, **(dict(error=0.0) | c)), slow, total), (joint(name, hand_k=1000.0, hand_d=20.0, **c), way, takes))]
        done = many(jobs)
        for n, (words, _) in enumerate(cases):
            cells = []
            for k, (a, b) in enumerate(((5000, 6000), (2000, 3100))):
                v = np.gradient(tool(jobs[2 * n + k][0], done[2 * n + k]), .001)[a:b]
                cells.append(np.ptp(v - np.convolve(np.pad(v, 100, mode="edge"), np.ones(201) / 201, "valid")))
            print(f"  {name}, {words:50}: {cells[0]:4.0f} ({cells[1]:3.0f})")
        j = joint(name, hand_k=1e4, hand_d=20.0)
        v = np.gradient(tool(j, run(j, way, takes)), .001)[2000:3100]
        print(f"  {name}, {'held by something as hard as a clamp, 10,000 N/m':50}:   -- ({np.ptp(v - np.convolve(np.pad(v, 100, mode='edge'), np.ones(201) / 201, 'valid')):3.0f})")


# ---------------------------------------------------------------- the line

def line():
    import buses
    text = buses.load()
    now, cycle = buses.busy(text, 3), text["cycle"]["period"]
    print(f"\nA CAN line with three joints is {100 * now:.0f} % busy today, {100 * buses.BUSY:.0f} are allowed. With 0x2776, 4 bytes, from each joint: " + ", ".join(
        f"{words} {100 * (now + 3 * buses.longest(4) / (every * cycle) / buses.RATE):.0f} %" for words, every in (("every 2 ms", 1), ("every 4 ms", 2))))


def picture():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ink, soft, grid, blue, grey = "#191919", "#666666", "#e4e4e4", "#257de0", "#8c8c8c"
    plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "Arial", "DejaVu Sans"], "font.size": 10})
    fig, (left, right) = plt.subplots(1, 2, figsize=(12, 4.6), gridspec_kw=dict(wspace=.2, width_ratios=(1, 1.05)))
    names, alone, helped = arm.for_picture()
    x = np.arange(len(names))
    left.axhspan(20, 25, color="#ece9df", zorder=0)
    left.text(len(names) - .45, 22.5, "easy for one arm\n(EN 1005-3)", ha="left", va="center", color=soft, fontsize=9)
    for at, values, colour in ((-.19, alone, grey), (.19, helped, blue)):
        left.bar(x + at, values, width=.34, color=colour, zorder=2)
        for a, v in zip(x, values):
            left.text(a + at, v + .8, f"{v:.0f}", ha="center", va="bottom", color=ink)
    left.set_xticks(x, names, color=ink)
    left.set_xlim(-.6, len(names) + .75)
    left.set_ylim(0, 62)
    left.set_ylabel("N at the hand", color=soft)
    left.set_title("What moves each joint alone, 450 mm out", loc="left", fontsize=11, color=ink)
    left.legend([plt.Rectangle((0, 0), 1, 1, color=c) for c in (grey, blue)], ["the motors carry the weight only", "the target gives way to the push"], loc="upper right", frameon=False, labelcolor=ink, handlelength=1.1)

    way, total = led()
    for (words, k), colour in zip(FRICTIONS, ("#86b6ef", "#257de0", "#104281")):
        j = joint("J2", friction=k, **HAND)
        rows = run(j, way, total)
        right.plot(np.arange(len(rows)) / 1000 - 1.2, rows[:, 6], color=colour, lw=2, label=words, solid_capstyle="round")
    right.axhline(alone[1], color=soft, lw=1.5, dashes=(6, 4))
    right.text(-.18, alone[1] - 1.2, f"weight only: {alone[1]:.0f}", ha="left", va="top", color=ink)
    right.set_xlim(-.2, total - 1.2)
    right.set_ylim(0, 62)
    right.set_xlabel("seconds", color=soft)
    right.set_title("The shoulder (J2) led 150 mm by a hand in 2.5 s, simulated: N at the hand", loc="left", fontsize=11, color=ink)
    right.text(4.0, 14, "the tool stands, the hand still leans on it", ha="right", va="bottom", color=soft, fontsize=9)
    right.legend(title="Friction in the joint: three lines, one on the other", loc="upper right", bbox_to_anchor=(1, .8), frameon=False, labelcolor=ink, alignment="left")
    right.get_legend().get_title().set_color(soft)
    for ax in (left, right):
        ax.grid(axis="y", color=grid, lw=1)
        ax.set_axisbelow(True)
        for s in ("top", "right", "left"):
            ax.spines[s].set_visible(False)
        ax.spines["bottom"].set_color("#bdbdbd")
        ax.tick_params(colors=soft, length=0)
        ax.tick_params(axis="x", labelcolor=ink)
    fig.subplots_adjust(left=.055, right=.985, top=.91, bottom=.125)
    fig.savefig(HERE / "push.png", dpi=110)
    print("\nwritten: push.png")


JOBS = {"feel": feel, "push": push, "follow": follow, "rest": rest, "errors": errors, "calm": calm, "line": line, "picture": picture}

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    for name in sys.argv[1:] or JOBS:
        JOBS[name]()
