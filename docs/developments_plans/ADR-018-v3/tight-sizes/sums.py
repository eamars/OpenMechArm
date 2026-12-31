"""The sums behind README.md: what looser fits, looser pins and less flat seats do to the arm. Reads the repo, changes nothing.
Run from the repo's root:  python docs/developments_plans/ADR-018-v3/tight-sizes/sums.py [arm|stops|change|pin|face|posts] ...     all six: some two minutes
                           python docs/developments_plans/ADR-018-v3/tight-sizes/sums.py fetch loose air 100 101     these made arms take their touch probe, through the whole simulated chain
By sum, nothing measured. "At worst" is the worst arm in twenty, as in ../measuring/README.md. measuring/reach_more.py has to have run once."""
import math
import os
import sys
import tempfile
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path[:0] = [str(REPO / n) for n in ("docs/developments_plans/ADR-018-v3/measuring", "sim/apps", "sim", "CAD", "arm", "moves", "Software")]
import numpy as np  # noqa: E402
import tolerance  # noqa: E402
from workers import side_by_side  # noqa: E402

JOINTS = ("J1", "J2", "J3", "J4", "J5", "J6")
RING = {"J1": .035, "J2": .035, "J3": .030, "J4": .030, "J5": .030, "J6": .030}            # mm, h7: how far under its name each joint's own ring may be (EYOU's drawings)
PIN = (3.992, 4.000)                        # a needle roller, a hair under its name
BORE = .1                                   # mm a joint's own bore may be over its name: on EYOU's drawing of the PHU14. None is given for the two others, taken alike
AIR, GROOVE = .5, .2                        # mm to each side: an M8 in its hole; a base post in its groove under the top plate
# what each drawing asks, mm: how much wider than its name a hole may be; how far the plug, or the plain pin in its place, is under it, at the least and at the most;
# and how far J1 may lean, mm over 100, by the base's posts and the floors they stand on
TODAY = dict(pocket={j: r for j, r in RING.items()} | {"J6": .074}, rim=.030, plug_hole=.027, plug=(.02, .05), slot=.03, round=.012, flat=.03, base=.1)
# the seats stay asked flat to 0.03; 0.05 is to be on the safe side
LOOSE = dict(pocket=dict.fromkeys(JOINTS, .1), rim=.1, plug_hole=.1, plug=(.03, .03), slot=.1, round=.1, flat=.05, base=.1)
SETS = {
    "as drawn today": TODAY,
    "pockets and rim +0.1 / 0": TODAY | {k: LOOSE[k] for k in ("pocket", "rim")},
    "plain pins for plugs, their holes +0.1 / 0": TODAY | {k: LOOSE[k] for k in ("plug_hole", "plug")},
    "both pin holes 4.00 to 4.10": TODAY | {"slot": .1, "round": .1},
    "seats flat to 0.05": TODAY | {"flat": .05},
    "all of these": LOOSE,
    "all of these, and the base's posts within 0.1": LOOSE | {"base": .17},
    "all of these, but the round pin holes reamed, H7": LOOSE | {"round": .012},
}
MANY = 400_000


def beside(chance, room):
    """How far, two ways, a round thing sits beside the middle of a hole that is wider by `room`: anywhere it can."""
    far, way = room / 2 * np.sqrt(chance.uniform(0, 1, len(room))), chance.uniform(0, 2 * np.pi, len(room))
    return np.stack([far * np.cos(way), far * np.sin(way)], 1)


def in_its_pocket(chance, joint, s, many=MANY):
    return beside(chance, chance.uniform(0, s["pocket"][joint], many) + chance.uniform(0, RING[joint], many))


def on_the_output(chance, joint, s, many=MANY):
    """The part that sits on this joint, beside the joint's axis: at J1 by its rim, else by the plug in its own hole and in the joint's bore."""
    if joint == "J1":
        return beside(chance, chance.uniform(0, s["rim"], many) + chance.uniform(0, .030, many))
    plug = lambda: chance.uniform(*s["plug"], many)
    return beside(chance, chance.uniform(0, s["plug_hole"], many) + plug()) + beside(chance, chance.uniform(0, BORE, many) + plug())


def pin_beside(chance, s, many=MANY):
    pin = chance.uniform(*PIN, many)
    return sum((4.0 + chance.uniform(0, s[k], many) - pin) / 2 * chance.uniform(-1, 1, many) for k in ("slot", "round"))


def sizes(s, usual):
    """The spreads of the arm's numbers (arm/measuring.py, Shape) with these sizes: what each joint's place, the parts on the outputs and the zeros get on top of the 0.1 between a part's two seats."""
    usual, chance = usual.copy(), np.random.default_rng(1)
    zero = pin_beside(chance, s).std()
    for i, joint in enumerate(JOINTS):
        play = in_its_pocket(chance, joint, s).var(0).mean() + (on_the_output(chance, JOINTS[i - 1], s).var(0).mean() if i else 0)
        _, out, pin_at, _ = tolerance.SEATS[joint]
        usual[8 * i + 2:8 * i + 4] = math.sqrt(.1 ** 2 / 3 + play)
        usual[8 * i + 4:8 * i + 6] = s["flat"] / out / math.sqrt(3)
        usual[8 * i + 7] = zero / pin_at
    usual[:2] *= s["base"] / .1
    return usual


# ---- the tool, before the arm is measured and after
def begin():
    global table, o
    sys.argv[1:] = []                       # table.py would take our words for its number of arms
    import table
    import measure_once as o
    table.begin()


def one_set(job):
    label, arms = job
    usual = sizes(SETS[label], o.seats())
    plan = o.Plan(table.ways, o.chosen(table.ways, table.POSTS, 100, usual, table.ask))
    before, after = (np.array(o.tried(plan, table.work, usual, arms, measured, seed=5)) for measured in (False, True))
    return label, before, after, np.linalg.norm(at_the_probe(usual, arms), axis=1)


def at_the_probe(usual, arms):
    """mm that an arm which was never measured comes beside its touch probe's holder, three ways, one row for each arm."""
    import tool_change
    q = np.asarray(tool_change.solve(tool_change.waiting(tool_change.TOOLS.index("touch probe"))))[None]
    sag = o.ms.sags(q, o.shape.tip(np.zeros(o.ARM), q, 0.0, (0, 0, 0)))
    drawn, chance, out = o.shape.tip(np.zeros(o.ARM), q, 0.0, (0, 0, 0)), np.random.default_rng(3), []
    for _ in range(4 * arms):
        x, unknown = o.ms.made(o.shape_of(usual), chance, o.ENCODER)
        y = np.append(x[:76], 0.0)
        y[48:51] = 0
        out.append((o.shape.tip(y, q, sag, (0, 0, 0), unknown=unknown) - drawn)[0])
    return np.array(out)


def arm(arms=300):
    of = lambda v: f"{np.median(v):.2f}, {np.percentile(v, 95):.2f}"
    print(f"\nThe tool, {arms} made arms for each row: the usual one, and the worst in twenty. mm")
    print(f"  {'':<54}{'not measured:':>16}{'at a holder':>14}{'at the probe':>14}{'over 1.2 there':>16}   {'measured:':>12}{'over the plate':>16}{'leaning 30':>13}{'at a holder':>13}{'under 0.1':>11}")
    with side_by_side(len(SETS), initializer=begin) as pool:
        for label, before, after, probe in pool.map(one_set, [(k, arms) for k in SETS]):
            print(f"  {label:<54}{of(before[:, 0]):>16}{of(before[:, 3]):>14}{of(probe):>14}{(probe > 1.2).mean():>15.0%} {'':>13}{of(after[:, 0]):>17}{of(after[:, 1]):>13}{of(after[:, 3]):>13}{(after[:, 0] < .1).mean():>10.0%}", flush=True)


# ---- the shoulder's two stops
def stops():
    print("\nThe shoulder's two rubber rings: by how much one is met before the other, mm. 0.5 is allowed")
    for label in ("as drawn today", "pockets and rim +0.1 / 0", "plain pins for plugs, their holes +0.1 / 0", "all of these"):
        s, chance = SETS[label], np.random.default_rng(2)
        threads = sum(.05 * np.sqrt(chance.uniform(0, 1, MANY)) * np.cos(chance.uniform(0, 2 * np.pi, MANY)) for _ in range(2))
        keys = sum(chance.uniform(-.05, .05, MANY) for _ in range(2))
        differ = np.abs(threads + keys + 2 * (in_its_pocket(chance, "J2", s) + on_the_output(chance, "J2", s))[:, 0])
        most = .1 + .1 + s["pocket"]["J2"] + RING["J2"] + s["plug_hole"] + s["plug"][1] + BORE + s["plug"][1]
        print(f"  {label:<44} as a rule {np.median(differ):.2f}, one arm in a hundred over {np.percentile(differ, 99):.2f}, all at its worst {most:.2f}; over 0.5: {(differ > .5).mean():.2%}")


# ---- another joint in an old one's place
def change(many=200_000):
    """As sim/marks_check.py's after_a_change(), but with our metal the same before and after, and each fit anywhere in its tolerance instead of always at its widest."""
    import dims
    import marks_check as m
    import solids
    import tool_change as tc
    print(f"\nAnother joint in the old one's place, its zero by its pin: how far the tool face then comes over the probe's holder, whose mouths catch {m.CATCHES} mm")
    held = tc.solve(tc.waiting(tc.TOOLS.index("touch probe")))
    for label in ("as drawn today", "pockets and rim +0.1 / 0", "both pin holes 4.00 to 4.10", "plain pins for plugs, their holes +0.1 / 0", "all of these"):
        s, line = SETS[label], []
        for i, j in enumerate(("J1", "J2", "J3")):
            chance = np.random.default_rng(4)
            u = lambda low, high: chance.uniform(low, high, many)
            twice = lambda ours, theirs: beside(chance, ours + theirs()) - beside(chance, ours + theirs())
            pocket = twice(u(0, s["pocket"][j]), lambda: u(0, RING[j]))
            if j == "J1":
                link = twice(u(0, s["rim"]), lambda: u(0, .030))
            else:
                plug = u(*s["plug"])
                link = twice(u(0, s["plug_hole"]) + plug, lambda: 0) + twice(plug, lambda: u(0, BORE))
            room = lambda k: (4.0 + u(0, s[k]) - 3.996) / 2
            slot, hole = room("slot"), room("round")
            pin = slot * (u(-1, 1) - u(-1, 1)) + hole * (u(-1, 1) - u(-1, 1))
            axis, (far, at) = tc.ARM.axes[i], dims.ZERO_AT[j]
            ways = np.stack([solids.around(axis, 0), solids.around(axis, 90)])
            after = np.eye(4)
            for later in range(i + 1, 6):
                after = after @ tolerance.about(tc.ARM.axes[later], tc.ARM.points[later], held[later])
            reach = (after @ tc.ARM.home)[:3, 3] - tc.ARM.points[i]
            reach = reach - axis * (axis @ reach)
            pocket, link = pocket @ ways, link @ ways
            turns = pin / far - (pocket + link) @ np.cross(axis, solids.around(axis, at)) / far
            back = tolerance.about(axis, np.zeros(3), held[i])[:3, :3]
            off = np.linalg.norm(pocket @ back + link + np.outer(turns, np.cross(axis, reach)), axis=1)
            line.append(f"{j} {np.median(off):.2f} mm as a rule, too far {np.mean(off > m.CATCHES):.1%}")
        print(f"  {label:<54}" + "; ".join(line))
    print("  The same as sim/marks_check.py counts it, every fit at its widest each time:")
    for label in ("as drawn today", "all of these"):
        s = SETS[label]
        if label != "as drawn today":                      # else the check's own figures
            m.PIN = (s["slot"] + s["round"] + .008) / 2
            for j in ("J1", "J2", "J3"):
                m.BACK_ON[j] = s["pocket"][j] + RING[j], s["rim"] + .030 if j == "J1" else s["plug_hole"] + BORE + 2 * s["plug"][1]
        print(f"  {label:<54}" + "; ".join(f"{j} {np.median(off):.2f} mm as a rule, too far {np.mean(off > m.CATCHES):.1%}" for j in ("J1", "J2", "J3") for off in [m.after_a_change(j)["pin"][0]]))


def pin():
    print("\nThe zero pin: how far a joint's 0 may be off by the play of the pin in slot and round hole")
    for label in ("as drawn today", "all of these, but the round pin holes reamed, H7", "both pin holes 4.00 to 4.10"):
        s = SETS[label]
        most, usual = (s["slot"] + s["round"] + 2 * (4 - PIN[0])) / 2, np.median(np.abs(pin_beside(np.random.default_rng(1), s)))
        print(f"  {label:<50} {usual:.3f} mm as a rule, {most:.3f} at the most: " + ", ".join(f"{j} {math.degrees(usual / tolerance.SEATS[j][2]):.2f} and {math.degrees(most / tolerance.SEATS[j][2]):.2f}°" for j in JOINTS))


def face():
    """A joint's output drawn down onto a seat that is not flat: as if its flange, a full steel disc as thick as it stands out, took the seat's whole shape, a saddle, and our part none of it."""
    print("\nThe strain in a joint's output if it took the whole shape of a seat, MPa:")
    for kind, screws, thick in (("PHU20, J1 and J2", 62, 12.5), ("PHU17, J3", 54, 10.5), ("PHU14, the wrist", 44, 10.0)):
        print(f"  {kind:<18}" + "   ".join(f"flat to {flat}: {205e3 / 1.3 * (flat / (screws / 2) ** 2) * thick / 2:3.0f}" for flat in (.01, .03, .05)))


# ---- the posts
def in_their_holes(chance, many, at, middle, groove=None):
    """How a plate on these screws may lie: its middle beside its place, two ways, and turned, rad. It lies anywhere where every screw still has air. groove: no more than that towards the middle and away from it."""
    at, out = np.array(at, float) - middle, np.empty((0, 3))
    wide = 3 * AIR / np.linalg.norm(at - at.mean(0), axis=1).max()
    while len(out) < many:
        x = chance.uniform(-1, 1, (4 * many, 3)) * [AIR + wide * np.linalg.norm(at.mean(0)), AIR + wide * np.linalg.norm(at.mean(0)), wide]
        there = x[:, None, :2] + x[:, None, 2:] * np.stack([-at[:, 1], at[:, 0]], 1)
        fits = (np.linalg.norm(there, axis=2) < AIR).all(1)
        if groove:
            fits &= (np.abs((there * at).sum(2)) / np.linalg.norm(at, axis=1) < groove).all(1)
        out = np.concatenate([out, x[fits]])
    return out[:many]


def stands(chance, many):
    """The arm against the touch probe's holder, by the air at both ends of the base's four posts and of the holder's two: a shift, two ways, and a turn about J1, rad."""
    import tool_change
    from dims import POST_AT, PROBE_POSTS
    holder = tool_change.holder_at("touch probe")
    its = [(holder @ [x, y, 0, 1])[:2] for x, y in PROBE_POSTS]
    base = [(x * POST_AT, y * POST_AT) for x in (-1, 1) for y in (-1, 1)]
    zero = np.zeros(2)
    return (in_their_holes(chance, many, base, zero, GROOVE) + in_their_holes(chance, many, base, zero)
            - in_their_holes(chance, many, its, zero) - in_their_holes(chance, many, its, zero)), holder[:2, 3]


def posts(many=4000):
    """What the ends of the touch probe's two posts and of the base's four need."""
    begin()
    chance = np.random.default_rng(6)
    aside = lambda room, k=1: np.pad(beside(chance, np.full(many, room / math.sqrt(k))), ((0, 0), (0, 1)))           # k posts lean each its own way and share it
    print("\nThe touch probe's holder and a new arm, mm beside each other: the usual one, the worst in twenty, and how many are over 1.2 mm")
    for label in ("as drawn today", "all of these"):
        off = at_the_probe(sizes(SETS[label], o.seats()), many // 4)
        move, there = stands(chance, many)
        loose = off + np.pad(move[:, :2] + move[:, 2:] * [-there[1], there[0]], ((0, 0), (0, 1)))
        for what, at in (("counted as until now", off), ("and the air at all posts' ends", loose), *((f"  the same, the posts' ends square within {s}", loose + aside(2 * s / 20 * 84, 2) + aside(2 * s / 34 * 98.5, 4)) for s in (.05, .1, .2))):
            far = np.linalg.norm(at, axis=1)
            print(f"  {label:<16} {what:<48} {np.median(far):.2f}, {np.percentile(far, 95):.2f}, {(far > 1.2).mean():.0%}")
    pull, e, d, long = 12 / (.2 * .008), 69e3, 34.0, 98.5                    # N, an M8 at 12 N·m; MPa; a base post, mm
    post, plate = long / (4 * e * math.pi * d ** 4 / 64), lambda thick, out: (math.log(out / (d / 2)) - .4) / (4 * math.pi * e * thick ** 3 / 10.92)
    gives = post + plate(12, 60)                                             # rad for each N·mm: the post held at its far end, and the plate round its foot (roughly)
    print(f"  A base post whose end slants: its screw draws it flat all over up to {pull * d / 8 * gives * d:.3f} mm over the end, and at {pull * d / 2 * gives * d:.2f} it stands on one edge. Roughly")
    for short in (.05, .1):
        print(f"  One base post {short} shorter than the three others: J1's seat twists by {short / 4 / 45 ** 2 * 42 ** 2:.3f} mm, and J1 leans by {short / 90 * 100:.2f} mm over 100 at the most, with two of them so")


# ---- through the chain: does an arm made so get its touch probe, never having been measured?
FIRST = {}          # the check as it is: a worker takes several arms, and each begins from there, not from the arm before it


def fetch(job):
    label, seed, air = job
    import measure_check as mc
    was, mc.crooked = FIRST.setdefault("its", (mc.touched.seats, mc.crooked))
    mc.touched.seats = lambda shape: sizes(SETS[label], was(shape))
    if air:
        import mujoco
        crooked, (x, y, turn) = mc.crooked, stands(np.random.default_rng(1000 + seed), 1)[0][0]

        def stands_aside(model, numbers):                   # the whole arm beside the holder and turned against it
            crooked(model, numbers)
            first, by, quat = model.body("link1").id, np.array([math.cos(turn / 2), 0, 0, math.sin(turn / 2)]), np.zeros(4)
            c, s = math.cos(turn), math.sin(turn)
            model.body_pos[first] = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]) @ model.body_pos[first] + [x / 1000, y / 1000, 0]
            mujoco.mju_mulQuat(quat, by, model.body_quat[first].copy())
            model.body_quat[first] = quat
        mc.crooked = stands_aside
    with tempfile.TemporaryDirectory() as folder:
        b = mc.Bench(seed, folder)
        no, began = b.asks("switch on") or b.hand.do("set zeros fine"), b.arm.clock.now
        there = lambda: (b.hand.doing or "").startswith("touching the base plate")
        while not no and b.hand.busy and not there() and b.arm.clock.now - began < 60:
            b.arm.clock.run(0.05)
        return label, seed, "" if not no and there() else no or b.hand.failed or "?"


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if sys.argv[1:2] == ["fetch"]:
        label, air = {"loose": "all of these", "today": "as drawn today"}[sys.argv[2]], sys.argv[3] == "air"
        with side_by_side(8) as pool:
            for _, seed, no in pool.map(fetch, [(label, int(n), air) for n in sys.argv[3 + air:]]):
                print(f"  {label}{', with the air of the M8' if air else ''}, arm {seed}: {no or 'has its probe'}", flush=True)
    else:
        for name in sys.argv[1:] or ("pin", "stops", "change", "face", "posts", "arm"):
            globals()[name]()
