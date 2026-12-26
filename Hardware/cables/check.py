"""Checks the arm's cables as they are laid, laid.json, against the arm as it is drawn today: python Hardware/cables/check.py

Fails on a wire that bends too tightly, stands in a part or in another wire, does not end in its socket, goes past one of its holds, breaks too early where it turns with a joint, or is not as long as it is cut; and on a section's STEP file
that is not of these wires. Takes about a minute.
"""
from __future__ import annotations
import json, sys, tomllib
import numpy as np
import draw, lay

TOUCHES = 14.0                          # mm from the middle of the bundle at a hold's edge, within which a wire is one of those that go through it
PART, WIRE = 0.5, 0.3                   # mm that a wire may stand in a part, or in another wire: its skin is soft, a hold is there to press it, and the room is reckoned on a grid of 1 mm


def turning(rows):
    """Where the wires turn with a joint, between its two holds: how many full swings the finest strands last, by arm/wiring.py's sum, with each wire's own bends. [(swings, joint, cable, where)]"""
    w, text, items = lay.wiring, lay.wiring.load(), lay.solids.bought_items.shapes(("wired camera", "boards")); runs = w.runs(items)
    walk, names, out = w.track([s for n in w.STRETCHES for s in runs.get(n, [])]), {s["name"]: s for s in items}, []
    limits = {j["name"]: j["limit"] for j in tomllib.loads((w.HERE / "arm.toml").read_text(encoding="utf-8"))["joint"]}
    for joint, holds in text["bore"].items():
        behind, before = (w.held(walk, names[h], w.reach_of(joint)) for h in holds); behind = max(behind); before = min(s for s in before if s > behind)
        ends = [np.array(min(walk, key=lambda q: abs(q[0] - s))[1]) for s in (behind, before)]; (low, high), at = limits[joint], text["laid"]["at"][joint]; half = max(high - at, at - low)
        for r in rows:
            y, bend, u = lay.curve(r["line"]); near = [np.linalg.norm(y - e, axis=1) for e in ends]
            if max(d.min() for d in near) > TOUCHES: continue
            a, b = sorted(int(d.argmin()) for d in near); free = u[b] - u[a]
            if free < 60: continue                                      # it ends at this joint, beside the hold
            kind = next(k for k in text["kind"].values() if "strand" in k and "copper" in k and abs(k["outside"] - r["s"]["wire"]) < .06)
            away = np.minimum(u[a:b + 1] - u[a], u[b] - u[a:b + 1]); k = int((bend[a:b + 1] * np.sin(np.radians(half) * away / free / 2)).argmax())
            out.append((w.swings(w.strain(kind, half, free, [(1 / max(bend[a + k], 1e-9), away[k])])), joint, r["s"]["cable"], y[a + k].round().tolist()))
    return sorted(out)


def main():
    laid, bad = json.loads((lay.HERE / "laid.json").read_text(encoding="utf-8")), []
    names = [s["cable"] for s in lay.ropes()]
    if sorted(set(names)) != sorted(laid) or len(names) != sum(len(c["wires"]) for c in laid.values()):
        print("FAIL  arm/cables.toml has other cables with a drawn way than laid.json: run Hardware/cables/lay.py"); return 1
    lay.field(); turn = {n: iter(c["wires"]) for n, c in laid.items()}; lines = [np.array(next(turn[n])["way"]) for n in names]
    rows, cross = lay.judge(lines); way = lay.tracks(lay.ropes())
    for r, line in zip(rows, lines):
        r["line"] = line
        s, n = r["s"], r["s"]["cable"]; least = lay.BENDS[s["skin"]][1]
        if r["tight"] < least * .98: bad.append(f"{n}: bends at {r['tight']:.1f} times its thickness at {r['at']}, {least:g} is the least")
        if r["deep"] > PART: bad.append(f"{n}: {r['deep']:.1f} mm in the {r['into']} at {r['where']}")
        for end, k in zip(s["ends"], (0, -1)):
            off = np.linalg.norm(line[k] - s["corners"][k])
            if s["held"][k] >= 0 and off > .5: bad.append(f"{n}: ends {off:.1f} mm beside its place at {end}")
        a, b = way["first"][s["i"]], way["first"][s["i"] + 1]; drawn = way["p"][a:b][way["ok"][a:b]]
        for hold, at in lay.HOLDS.items():      # each hold that its drawn way goes through
            to = np.linalg.norm(drawn - at, axis=1) if len(drawn) else np.array([99.0]); k = int(to.argmin())
            if to[k] < lay.CHANNEL and (off := np.linalg.norm(r["y"] - drawn[k], axis=1).min()) > way["thick"][a:b][way["ok"][a:b]][k] + 1.5: bad.append(f"{n}: passes {off:.0f} mm beside the {hold}")
    bad += [f"{a} and {b}: {deep:.1f} mm in each other at {at}" for deep, a, b, at in cross if deep > WIRE]
    for n, c in laid.items():
        over = min(c["cut"] - lay.to_cut(r["s"], r["long"]) for r in rows if r["s"]["cable"] == n)
        if not -1 <= over <= 11: bad.append(f"{n}: cut to {c['cut']} mm, which is {over:.0f} mm more than it is drawn, with its ends")
    lasts = turning(rows); bad += [f"{n}: lasts about {k:,.0f} full swings of {j}, by its bend at {at}; {lay.wiring.WANTED:,} are wanted" for k, j, n, at in lasts if k < lay.wiring.WANTED]
    bad += draw.stale()
    open_ = [n for n in laid if "not final" in laid[n]]
    print(f"{len(laid)} cables of {len(lay.H.harness())} are laid, {len(rows)} lines, {sum(r['long'] for r in rows) / 1000:.1f} m. The others have no drawn way yet.")
    for skin, (ask, _) in lay.BENDS.items():
        mine = [lay.curve(line) for r, line in zip(rows, lines) if r["s"]["skin"] == skin]; wide = [r["s"]["wire"] for r in rows if r["s"]["skin"] == skin]
        over = [float(((bend * d > 1 / ask) * np.gradient(u)).sum()) for (_, bend, u), d in zip(mine, wide)]
        print(f"{skin}: {100 * sum(over) / sum(u[-1] for *_, u in mine):.0f} % of its length bends tighter than the {ask:g} times that a maker asks.")
    print(f"Where the wires turn, the {lasts[0][2]} lasts the shortest: about {lasts[0][0]:,.0f} full swings of {lasts[0][1]}, by a sum that is good to a factor of ten.")
    print(f"Way not final: {', '.join(open_)}."); [print("FAIL ", b) for b in bad]
    print("Verdict:", f"FAIL, {len(bad)} wrong" if bad else "pass"); return bool(bad)


if __name__ == "__main__":
    sys.exit(main())
