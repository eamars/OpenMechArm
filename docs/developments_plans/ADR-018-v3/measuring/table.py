"""The rows behind the page: python docs/developments_plans/ADR-018-v3/measuring/table.py [arms]. Writes out/software/v3/table.json."""
import json, os, sys, time
os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
import measure_once as o
from workers import side_by_side  # noqa: E402

ARMS = int(sys.argv[1]) if sys.argv[1:] else 300
PLATE, BED, POSTS = ("top", "edge"), ("top", "edge", "bed"), ("top", "edge", "posts")
ALL, STEEL = ("top", "edge", "bed", "posts"), ("top", "edge", "balls")
W = {"known": 0.05}
JOBS = [("not measured, only its pins", None, 18, {}), ("v2's 18 places on the base plate", "v2", 18, {})]
JOBS += [(f"base plate, {n} places", PLATE, n, {}) for n in (40, 100, 200)]
JOBS += [(f"base plate, {n} places, its width known to 0.05", PLATE, n, W) for n in (100, 200)]
JOBS += [("base plate and printing plate, 100 in all", BED, 100, {})]
JOBS += [(f"base plate and the holders' posts, {n} in all", POSTS, n, {}) for n in (40, 60, 80, 100, 150, 200)]
JOBS += [(f"a ball plate made for it, with the base plate, {n}", STEEL, n, {"known": 0.03}) for n in (100, 200)]
JOBS += [("100, plate and posts: " + label, POSTS, 100, how) for label, how in (
    ("seats quite true", {"shift": 0.0, "lean": 0.0}), ("seats 0.2 off", {"shift": 0.2, "lean": 2e-3}), ("seats 0.4 off", {"shift": 0.4, "lean": 4e-3}),
    ("encoders 30 arc seconds", {"encoder": 30.0}), ("encoders 60", {"encoder": 60.0}), ("a cheap probe, 0.05, 3 times", {"repeats": 0.05 / 3 ** .5}))]
JOBS += [("200, plate and posts, width known: " + label, POSTS, 200, {**W, **how}) for label, how in (("seats 0.1 off", {}), ("seats 0.2 off", {"shift": 0.2, "lean": 2e-3}), ("seats 0.4 off", {"shift": 0.4, "lean": 4e-3}))]
JOBS += [("200, ball plate: seats 0.4 off", STEEL, 200, {"known": 0.03, "shift": 0.4, "lean": 4e-3})]
JOBS += [("not measured, seats " + label, None, 18, how) for label, how in (("quite true", {"shift": 0.0, "lean": 0.0}), ("0.2 off", {"shift": 0.2, "lean": 2e-3}), ("0.4 off", {"shift": 0.4, "lean": 4e-3}))]
work = ways = ask = None


def begin():
    global work, ways, ask
    try:
        import ctypes
        ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)      # below the others' work
    except Exception:
        pass
    work, ways = o.Work(), o.Ways()
    ask = o.asks(work)


def one(job):
    label, kinds, n, how = job
    how = dict(how)
    width = how.pop("known", 0)
    known, o.CALLIPER = bool(width), width or 0.03
    shift, lean = how.pop("shift", o.SHIFT), how.pop("lean", o.LEAN)
    usual = o.seats()
    truth = o.seats(shift, lean)
    fitted = o.seats(max(shift, o.SHIFT), max(lean, o.LEAN))            # what the fit is told a seat may be off by
    pick = ways.v2 if kinds in (None, "v2") else o.chosen(ways, kinds, n, fitted, ask, known)
    plan = o.Plan(ways, pick, known)
    rows = o.tried(plan, work, fitted, ARMS, kinds is not None, truth, **how)
    return label, rows, [int((plan.kind == k).sum()) for k in range(5)], pick


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    t = time.time()
    print(f"{ARMS} arms for each row: the usual arm, and the worst in twenty\n{o.HEAD}", flush=True)
    out = {}
    with side_by_side(8, initializer=begin) as pool:
        for label, rows, kinds, pick in pool.map(one, JOBS):
            m, w = o.say(label, rows)
            out[label] = {"usual": m.round(4).tolist(), "worst in 20": w.round(4).tolist(), "worst": np.max(rows, 0).round(4).tolist(), "touches: top, edges, bed, posts, balls": kinds, "pick": pick}
    (o.OUT / "table.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(round(time.time() - t), "s")
