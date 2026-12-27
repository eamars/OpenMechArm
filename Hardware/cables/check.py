"""Checks the arm's cables as they are laid, laid.json, against the arm as it is drawn today: python Hardware/cables/check.py

Metal, joints, printed skin, our own boards, holds and bought parts are read from their files in this folder at every run. Says "out of date" and fails when one of them within 6 mm of a wire, or the wire's own drawn way, is
no longer as it was when the wire was laid.

Fails on a wire that bends too tightly, stands in a part or in another wire, does not end in its socket, goes past one of its holds, breaks too early where it turns with a joint, is not as long as it is cut, or is too short to be plugged in while the piece of the skin that it hangs on is in the hand (reach.py); on a part or a wire that comes nearer than half a mm to
it while a joint turns through its whole travel (turn.py); and on a section's STEP file that is not of these wires. Takes two and a half minutes, one when nothing on the arm has changed since the last time.
"""
from __future__ import annotations
import json, os, sys
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")       # before numpy: each worker would reserve 1.5 GB for threads that find nothing to do
import numpy as np
import draw, lay, reach, turn as turning


def _laid():
    """laid.json, and its wires in the order of lay.ropes(); no wires where arm/cables.toml has other cables with a drawn way."""
    laid, names = json.loads((lay.HERE / "laid.json").read_text(encoding="utf-8")), [s["cable"] for s in lay.ropes()]; turn = {n: iter(c["wires"]) for n, c in laid.items()}
    same = sorted(set(names)) == sorted(laid) and len(names) == sum(len(c["wires"]) for c in laid.values())
    return laid, [next(turn[n]) for n in names] if same else []


def behind():
    """What is out of date, in words: the laid wires against the arm in this folder, and the STEP files against the laid wires. Nothing when all is as it was laid. Some seconds; a minute and a half when a file of the arm has changed."""
    _, wires = _laid()
    if not wires: return ["arm/cables.toml has other cables with a drawn way than laid.json: run Hardware/cables/lay.py"]
    lay.field(); return lay.changed(wires) + draw.stale()


def main():
    old = behind(); laid, wires = _laid(); lines = [np.array(w["way"]) for w in wires]
    if not wires: print("FAIL ", old[0]); return 1
    rows, cross = lay.judge(lines); bad, lasts = lay.wrong(lines, rows, cross); bad = old + [text for text, *_ in bad]
    for n, c in laid.items():
        over = min(c["cut"] - lay.to_cut(r["s"], r["long"]) for r in rows if r["s"]["cable"] == n)
        if not -1 <= over <= 11: bad.append(f"{n}: cut to {c['cut']} mm, which is {over:.0f} mm more than it is drawn, with its ends")
    bad += reach.short(laid)
    _, cuts, deep = turning.wires(); passing = turning.passing(); bad += cuts
    bad += [f"{n}: {what} comes within {max(mm, 0):.1f} mm of it, at {where}, with {joint} at {at:.0f} degrees; {turning.asked(what):g} mm are asked" for mm, joint, at, n, what, where in passing if mm < turning.asked(what)]
    print(f"{len(laid)} cables of {len(lay.H.harness())} are laid, {len(rows)} lines, {sum(r['long'] for r in rows) / 1000:.1f} m. The others have no drawn way yet.")
    for skin, (ask, _) in lay.BENDS.items():
        mine = [lay.curve(line) for r, line in zip(rows, lines) if r["s"]["skin"] == skin]; wide = [r["s"]["wire"] for r in rows if r["s"]["skin"] == skin]
        over = [float(((bend * d > 1 / ask) * np.gradient(u)).sum()) for (_, bend, u), d in zip(mine, wide)]
        print(f"{skin}: {100 * sum(over) / sum(u[-1] for *_, u in mine):.0f} % of its length bends tighter than the {ask:g} times that a maker asks.")
    print(f"Where the wires turn, the {lasts[0][2]} lasts the shortest: about {lasts[0][0]:,.0f} full swings of {lasts[0][1]}, by a sum that is good to a factor of ten.")
    bore = min(np.linalg.norm(j["face"] - j["rear"]) for j in turning.joints()) / 2; print(f"The sections' wires meet in the middle of the joints' bores, {bore:.0f} mm deep or more and at most {max(q[1] for q in deep):.1f} mm from the axis.")
    print("Each joint turned through its whole travel: " + (f"nearest passes the {passing[0][4]}, {passing[0][0]:.1f} mm from the {passing[0][3]}, with {passing[0][1]} at {passing[0][2]:.0f} degrees." if passing else f"nothing passes a wire nearer than {turning.LOOK:g} mm."))
    for b in bad: print("FAIL ", b)
    print("Verdict:", f"FAIL, {len(bad)} wrong" if bad else "pass"); return bool(bad)


if __name__ == "__main__":
    sys.exit(main())
