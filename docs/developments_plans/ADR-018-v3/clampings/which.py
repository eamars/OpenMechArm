"""Which clamping makes which hole, for each milled part, as CAD/cam.py plans it. Reads only."""
import sys, tomllib
from collections import defaultdict
sys.path[:0] = ["CAD", "arm", "sim"]
import cam, solids
how = tomllib.load(open("CAD/clampings.toml", "rb"))
for slug, h in how.items():
    if len(sys.argv) > 1 and slug not in sys.argv[1:]: continue
    name = h["name"]
    shape = solids.step(cam.step_file(name))
    drills = [any(c == "holes" or isinstance(c, dict) and "holes" in c for c in k["cut"]) for k in h["clamping"]]
    if not any(drills): print("==", name, "no holes"); continue
    print("==", name)
    for i, (k, hs) in enumerate(zip(h["clamping"], cam.holes_by_side(shape, [k["up"] for k in h["clamping"]], drills)), 1):
        by = defaultdict(list)
        for x in hs: by[round(2 * x["r"], 2)].append([round(float(v), 1) for v in x["at"]] + [round(float(x["height"]), 1)])
        print(f" {i} {k['up']} {k['from']}")
        for d, at in sorted(by.items()): print(f"    Ø{d:g} x{len(at)}", at[:10] if len(at) > 10 else at)
