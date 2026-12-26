"""Checks the arm's cables as they are laid, laid.json, against the arm as it is drawn today: python Hardware/cables/check.py

Fails on a wire that bends too tightly, stands in a part or in another wire, does not end in its socket, goes past one of its holds, or is not as long as it is cut; and on a section's STEP file
that is not of these wires. Takes about a minute.
"""
from __future__ import annotations
import json, sys
import numpy as np
import draw, lay

PART, WIRE = 0.5, 0.3                   # mm that a wire may stand in a part, or in another wire: its skin is soft, a hold is there to press it, and the room is reckoned on a grid of 1 mm


def main():
    laid, bad = json.loads((lay.HERE / "laid.json").read_text(encoding="utf-8")), []
    names = [s["cable"] for s in lay.ropes()]
    if sorted(set(names)) != sorted(laid) or len(names) != sum(len(c["wires"]) for c in laid.values()):
        print("FAIL  arm/cables.toml has other cables with a drawn way than laid.json: run Hardware/cables/lay.py"); return 1
    lay.field(); turn = {n: iter(c["wires"]) for n, c in laid.items()}; lines = [np.array(next(turn[n])["way"]) for n in names]
    rows, cross = lay.judge(lines); way = lay.tracks(lay.ropes())
    for r, line in zip(rows, lines):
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
        over = min(c["cut"] - lay.allowance(r["s"]) - r["long"] for r in rows if r["s"]["cable"] == n)
        if not -1 <= over <= 11: bad.append(f"{n}: cut to {c['cut']} mm, which is {over:.0f} mm more than it is drawn, with its ends")
    bad += draw.stale()
    open_ = [n for n in laid if "not final" in laid[n]]
    print(f"{len(laid)} cables of {len(lay.H.harness())} are laid, {len(rows)} lines, {sum(r['long'] for r in rows) / 1000:.1f} m. The others have no drawn way yet.")
    print(f"Way not final: {', '.join(open_)}."); [print("FAIL ", b) for b in bad]
    print("Verdict:", f"FAIL, {len(bad)} wrong" if bad else "pass"); return bool(bad)


if __name__ == "__main__":
    sys.exit(main())
