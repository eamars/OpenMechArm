"""Which part's error goes and which stays, one kind at a time and with nothing else wrong; and which of the arm's numbers no touch tells: python docs/developments_plans/ADR-018-v3/measuring/parts.py"""
import os, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import table
import numpy as np
import measure_once as o
from workers import side_by_side  # noqa: E402

BETWEEN = ["J1's seat against the base plate", "J1 to J2: shoulder bracket", "J2 to J3: upper arm", "J3 to J4: forearm", "J4 to J5: wrist bracket 1", "J5 to J6: wrist bracket 2"]
KINDS = {"shifted 0.1": lambda i: [8 * i + 2, 8 * i + 3], "leaned 0.1 in 100": lambda i: [8 * i, 8 * i + 1]}
OTHERS = {"the faces under the outputs, 0.03 flat": [8 * i + k for i in range(6) for k in (4, 5)], "along the axes, ours and EYOU's 0.3": [8 * i + 6 for i in range(6)], "the zeros by their pins": [8 * i + 7 for i in range(6)]}
PLANS = {"v2's 18": ("v2", 18, 0), "100 on plate and posts": (table.POSTS, 100, 0)}


def one(job):
    label, numbers, name = job
    usual, rng, rows = o.seats(), np.random.default_rng(3), []
    if name is None:
        plan = o.Plan(table.ways, table.ways.v2)
    else:
        kinds, n, width = PLANS[name]
        o.CALLIPER = width or 0.03
        plan = o.Plan(table.ways, table.ways.v2 if kinds == "v2" else o.chosen(table.ways, kinds, n, usual, table.ask, bool(width)), bool(width))
    for _ in range(80):
        X = np.zeros(plan.n)
        X[numbers] = usual[numbers] * o.S3 * rng.uniform(-1, 1, len(numbers))
        found = plan.measure(X, None, rng, usual, quiet=True) if name else np.zeros(plan.n)
        rows.append(table.work.left(X, None, found, None, name is not None))
    return np.median(rows, 0), np.percentile(rows, 95, 0)


def unseen(name):
    """Directions of the arm's numbers of which a measuring takes away less than half, and what they do at the tool."""
    kinds, n, width = PLANS[name]
    usual = o.seats()
    o.CALLIPER = width or 0.03
    plan = o.Plan(table.ways, table.ways.v2 if kinds == "v2" else o.chosen(table.ways, kinds, n, usual, table.ask, bool(width)), bool(width))
    a, d = plan.slope(np.zeros(plan.n), plan.q), plan.spread(usual)
    rows, _ = plan.rulers(np.zeros(plan.n))
    p = np.linalg.inv(a.T @ a / o.SIGMA ** 2 + np.diag(1 / d ** 2) + rows.T @ rows * 3 / o.CALLIPER ** 2)[:48, :48]
    s = d[:48]
    known = 1 - np.sqrt(np.diag(p)) / s
    values, ways_ = np.linalg.eigh(p / np.outer(s, s))
    b = table.ask[:, :48] * s
    far = lambda v: np.linalg.norm(b @ v)                    # all the places together, mm
    whole = np.sqrt(np.trace(b @ b.T))
    dark = values > 0.25
    return name, known, dark.sum(), np.sqrt(sum(values[k] * far(ways_[:, k]) ** 2 for k in np.flatnonzero(dark))), np.sqrt(np.trace(b @ (p / np.outer(s, s)) @ b.T)), whole


def never(kinds):
    """What stays when 700 touches of these kinds are felt without any error: that no touching there tells. With the arm's 48 numbers wrong and nothing else."""
    usual, rng, rows, before = o.seats(), np.random.default_rng(4), [], []
    o.SIGMA = 0.001
    plan = o.Plan(table.ways, o.chosen(table.ways, kinds, 700, usual, table.ask))
    for _ in range(60):
        X = np.zeros(plan.n)
        X[:48] = usual[:48] * o.S3 * rng.uniform(-1, 1, 48)
        rows.append(table.work.left(X, None, plan.measure(X, None, rng, usual, quiet=True), None))
        before.append(table.work.left(X, None, np.zeros(plan.n), None, False))
    a, d = plan.slope(np.zeros(plan.n), plan.q), plan.spread(usual)
    p = np.linalg.inv(a.T @ a / o.SIGMA ** 2 + np.diag(1 / d ** 2))[:48, :48]
    values = np.linalg.eigvalsh(p / np.outer(d[:48], d[:48]))
    return kinds, 1 - np.sqrt(np.diag(p)) / d[:48], (values > 0.81).sum(), (values < 0.01).sum(), np.median(before, 0), np.median(rows, 0), np.percentile(rows, 95, 0)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    groups = [(f"{part}, {kind}", of(i)) for i, part in enumerate(BETWEEN) for kind, of in KINDS.items()] + list(OTHERS.items())
    with side_by_side(8, initializer=table.begin) as pool:
        jobs = [(label, numbers, name) for label, numbers in groups for name in (None, *PLANS)]
        got = dict(zip([(j[0], j[2]) for j in jobs], pool.map(one, jobs)))
        print("Each error alone, the usual arm / the worst in twenty. mm over the printing plate; mm leaning over it; degrees against it; mm at a holder; degrees there\n")
        for label, _ in groups:
            print(label)
            for name in (None, *PLANS):
                m, w = got[label, name]
                print(f"   {name or 'not measured':<36}" + "   ".join(f"{a:.3f}/{b:.3f}" for a, b in zip(m, w)))
        for name, known, dark, theirs, left, whole in pool.map(unseen, PLANS):
            print(f"\n{name}: of 48 directions {dark} stay more than half unknown; they leave {theirs:.3f} of the {left:.3f} that is left, before it was {whole:.3f} (all places together, mm)")
            for i in range(6):
                print(f"   J{i + 1}: " + ", ".join(f"{w} {100 * k:.0f}%" for w, k in zip(("lean", "lean", "shift", "shift", "face", "face", "along", "zero"), known[8 * i:8 * i + 8])))
        print("\nFelt without any error, 700 touches: what stays is what touching there never tells")
        for kinds, known, dark, clear, before, m, w in pool.map(never, (table.PLATE, table.POSTS, table.STEEL)):
            print(f"\n{'+'.join(kinds)}: {clear} of 48 directions known to a tenth or better, {dark} not at all\n   before " + "   ".join(f"{a:.3f}" for a in before) + "\n   left   " + "   ".join(f"{a:.3f}/{b:.3f}" for a, b in zip(m, w)))
            for i in range(6):
                print(f"   J{i + 1}: " + ", ".join(f"{w} {100 * k:.0f}%" for w, k in zip(("lean", "lean", "shift", "shift", "face", "face", "along", "zero"), known[8 * i:8 * i + 8])))
