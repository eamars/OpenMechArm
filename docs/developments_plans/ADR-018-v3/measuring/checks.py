"""Two checks of measure_once.py's answer: holders that stand 4 mm beside their drawn place, and parts as tight as v2's drawings ask today. python docs/developments_plans/ADR-018-v3/measuring/checks.py"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import table
import numpy as np
import measure_once as o

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    table.begin()
    w, ways, usual = table.work, table.ways, o.seats()
    pick = o.chosen(ways, table.POSTS, 100, usual, table.ask)
    plan = o.Plan(ways, pick)
    print(o.HEAD)
    o.say("100, plate and posts, as in the table", o.tried(plan, w, usual, 150))
    keep = o.SPREAD.copy()
    for b in range(4):
        o.SPREAD[o.POST - o.ARM + 4 * b:o.POST - o.ARM + 4 * b + 2] = 4.0 / o.S3
    o.say("the same, holders up to 4 mm beside", o.tried(plan, w, usual, 150))
    o.SPREAD[:] = keep
    as_drawn = o.drawn_sizes
    print("as v2's drawings ask, each way: shift mm", (as_drawn[[8 * i + 2 for i in range(6)]] * o.S3).round(2), "lean mm over 100", (as_drawn[[8 * i for i in range(6)]] * o.S3 * 100).round(3))
    o.say("as v2's drawings ask, not measured", o.tried(plan, w, as_drawn, 150, False))
    o.say("as v2's drawings ask, 100 on plate and posts", o.tried(o.Plan(ways, o.chosen(ways, table.POSTS, 100, as_drawn, table.ask)), w, as_drawn, 150))
    o.say("the same with 200 and the width known to 0.05", (setattr(o, "CALLIPER", 0.05), o.tried(o.Plan(ways, o.chosen(ways, table.POSTS, 200, as_drawn, table.ask, True), True), w, as_drawn, 150))[1])
    # touches kept out of the fit, and how the probe is held
    rng, miss = np.random.default_rng(9), []
    same = np.setdiff1d(np.flatnonzero(np.isin(ways.spot, ways.spot[pick])), pick)          # the places of the plan, the probe held in other ways
    other = np.setdiff1d(np.flatnonzero(np.isin(ways.kind, (0, 1, 3))), same)
    for what, those in (("at the plan's own places, the probe held otherwise", same), ("at places the plan never touches, so that these are unknown themselves", other)):
        miss = []
        extra = o.Plan(ways, rng.choice(those, 40, replace=False))
        both = o.Plan(ways, [*pick, *extra.pick])
        for _ in range(100):
            X, unknown = both.made(usual, rng)
            read = both.touched(X, unknown, rng)
            sub = o.Plan.__new__(o.Plan)
            spread = both.spread(usual)
            weight = np.r_[np.ones(100), np.zeros(40)] / o.SIGMA ** 2
            Y = np.zeros(both.n)
            for _ in range(7):
                j, gap = both.slope(Y, read), both.gap(Y, read)
                Y = Y - np.linalg.solve(j.T @ (weight[:, None] * j) + np.diag(1 / spread ** 2), j.T @ (weight * gap) + Y / spread ** 2)
            miss.append(np.sqrt(np.mean(both.gap(Y, read)[100:] ** 2)))
        print(f"40 touches kept out of the fit, {what}, miss by, mm:", np.median(miss).round(3), "the usual arm,", np.percentile(miss, 95).round(3), "the worst in twenty")
    tilt = np.degrees(np.arccos(np.clip([-o.pt.t.ARM.fk(q)[2, 2] for q in plan.q], -1, 1)))
    for kind, name in ((0, "on the plate's top"), (3, "on the posts")):
        m = plan.kind == kind
        print(f"{name}: {m.sum()} touches at {len(np.unique(plan.spot[m]))} places, the probe leaning {np.percentile(tilt[m], [0, 50, 100]).round()} degrees off straight down", np.unique(plan.body[m], return_counts=True)[1])
