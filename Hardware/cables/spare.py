"""Chooses where each wire's length to spare lies: a small bow at each plug and lug, before the wire's first hold. Writes spare.toml, whose bows lay.py then lays: python Hardware/cables/spare.py, some minutes

Begins from the wires as they lie, laid.json. Of all the places on the wire's free end and all the ways out from there it takes one that keeps clear of the parts, also while a joint turns, and lies least in the way of other wires.
Where there is none for MM, it tries LESS; an end without any is written down under [none]. The bows of the printed skin's cables are entered by hand: theirs are as long as reach.py asks.
"""
from __future__ import annotations
import json, os, sys
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")       # before numpy: each worker would reserve 1.5 GB for threads that find nothing to do
import numpy as np
from scipy.spatial import cKDTree
import draw, holds, lay, turn
from workers import side_by_side

MM, LESS = 30.0, 20.0                   # mm more than the way it lies
FREE = 120.0                            # mm from a plug within which its bow lies
ROOM, AIR = .5, 1.6                     # mm to any part, and to the printed skin
TRIES = 14                              # places of each end that are tried against what turns
SKIP = ("lights, ", "sensors, ", "fan")         # the skin's cables
unit = holds.unit


def ends():
    """[(rope, which of its ends)] of all that get a bow."""
    return [(s, k) for s in lay.ropes() if s["skin"] != "USB" and not any(q in s["cable"] for q in SKIP) for k in (0, 1) if s["held"][k] >= 0 and lay.NEVER.get(s["cable"], {}).get("end") != s["ends"][k]]


def bow(y, u, c, w, way, mm):
    """The points of a bow, round where it turns."""
    a, b = (np.array([np.interp(c + q, u, v) for v in y.T]) for q in (-w, w)); top = mm / 2; q = np.radians(np.arange(0, 181, 20)); along = unit(b - a)
    return np.vstack([a + way * np.arange(0, max(top - w * .57, .1), 1.5)[:, None], (a + b) / 2 + way * max(top - w * .57, 0) + np.outer(-np.cos(q), along) * w + np.outer(np.sin(q), way) * w, b + way * np.arange(0, max(top - w * .57, .1), 1.5)[::-1, None]])


def places(s, k, y, mm, others, own, rad):
    """[(how bad, where along, way out, half its legs, its points)] for one end, the best first."""
    room = lay.air(); u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(y, axis=0), axis=1))]; r, w = s["d"] / 2, max(4 * s["wire"], 5.0); from_end = (lambda c: c) if k == 0 else (lambda c: u[-1] - c)
    at_tie = [from_end(u[np.linalg.norm(y - g[t], axis=1).argmin()]) for _, _, t, *g in s["ties"]]; first, last = max([s["held"][k], 0, *(float(from_end(u[lay.beside(box, y).argmin()])) + 3 for side, _, box in s["plugs"] if side == k)]) + w + 2, min([*(q - w - 2 for q in at_tie), FREE, u[-1] / 2 - (w if s["held"][1 - k] >= 0 else 0)]); out = []
    skin = np.array([n.startswith("skin, ") for n in room.names]); twisted = [(a, b) for *_, a, b in lay.turned(y)]
    for c in np.arange(first, max(last, first - 1) + .1, 3.0):
        c = from_end(c)
        if any(c + w + 2 > u[a] and c - w - 2 < u[b] for a, b in twisted): continue          # a bow there would wear where the wire turns with its joint
        t = np.array([np.interp(c + 2, u, v) - np.interp(c - 2, u, v) for v in y.T]); t = unit(t); a = unit(np.cross(t, [.3, .5, .81])); b = np.cross(t, a)
        for g in np.radians(np.arange(0, 360, 15)):
            way = a * np.cos(g) + b * np.sin(g); x = bow(y, u, c, w, way, mm); f = room(x)[0] - r; i = np.clip(np.round((x - room.low) / lay.GRID).astype(int), 0, np.array(room.f.shape) - 1); need = np.where(skin[room.who[tuple(i.T)]], AIR, ROOM)
            if (f < need).any(): continue
            d, j = others.query(x, k=5); deep = np.clip(rad[j] + r + .2 - d, 0, None) * (own[j] != s["i"]); out.append((float(deep.max(1).sum()) - .15 * float(np.minimum(f, 3).min()) + .01 * float(from_end(c)), c, way, w, x))
    return sorted(out, key=lambda q: q[0])


def _bows(path):
    """In a process of its own: the bows that are tried take the place of the wires in turn.py."""
    global REAL
    REAL = turn.wires()[0]; with_them = [(n, int(k), float(r), np.array(x)) for n, k, r, x in json.loads(open(path, encoding="utf-8").read())]
    turn.wires = lambda: (with_them, [], [])


def _parts(job): return turn._one(job)


def _wires(job):
    which, of = job; return [turn._least(k, section, n, x, r) for n, section, r, x in REAL[which::of] for k, _ in enumerate(turn.joints())]


def turning(tries):
    """{which try: mm} of all that something comes near while a joint turns."""
    path = lay.FIELD.with_name("bows.json"); path.write_text(json.dumps(tries), encoding="utf-8"); out = {}
    with side_by_side(8, initializer=_bows, initargs=(str(path),)) as pool:
        for rows in (*pool.map(_parts, [(q, 24) for q in range(24)]), *pool.map(_wires, [(q, 24) for q in range(24)])):
            for d in rows:
                for (_, name, what), (mm, *_) in d.items():
                    if name.split(" @ ")[0] != what: out[name] = min(out.get(name, 99.0), mm - turn.asked(what))
    path.unlink(); return out


def missing(lines):
    """What is not right with the length to spare, in words. How much each bow gives, lay.wrong() looks at."""
    none, bad = lay._SPARE.get("none", {}), []
    for s, line in zip(lay.ropes(), lines):
        if (n := lay.NEVER.get(s["cable"])):
            y, _, u = lay.curve(line); mm = lay.reaches(s, s["ends"].index(n["end"]), y, u)
            if mm > n["most"] or any(b.get("end") == n["end"] for b in s["bows"]): bad.append(f"{s['cable']}: reaches {mm:.0f} mm past its last tie at {n['end']}, {n['most']} are the most, and no bow: {n['why']}")
    for s, k in ends():
        if s["ends"][k] not in none.get(s["cable"], []) and not any(b.get("end") == s["ends"][k] for b in s["bows"]): bad.append(f"{s['cable']}: has no length to spare at {s['ends'][k]}, and spare.toml does not say that there is no room for it")
    return bad


def main():
    laid = json.loads((lay.HERE / "laid.json").read_text(encoding="utf-8")); its = {n: iter(c["wires"]) for n, c in laid.items()}; R = lay.ropes(); L = [lay.curve(np.array(next(its[s["cable"]])["way"]) if s["cable"] in its else holds.sampled(s["corners"]))[0] for s in R]
    if any(b for s in R for b in s["bows"] if not any(q in s["cable"] for q in SKIP)): sys.exit("spare.toml has bows for these wires already. They are chosen on wires that lie without any")
    own, rad = (np.concatenate([np.full(len(y), v) for y, v in zip(L, of)]) for of in ([s["i"] for s in R], [s["d"] / 2 for s in R])); tree = cKDTree(np.vstack(L)); found = {}
    for mm in (MM, LESS):
        for s, k in ends():
            if (s["i"], k) in found: continue
            if got := places(s, k, L[s["i"]], mm, tree, own, rad):
                pick = [q for i, q in enumerate(got) if not any(abs(q[1] - p[1]) < 5 and q[2] @ p[2] > .8 for p in got[:i])][:TRIES] or got[:TRIES]; found[s["i"], k] = (mm, pick)
        print(f"{mm:g} mm: {sum(v[0] == mm for v in found.values())} of {len(ends())} ends have room as the arm stands")
    tries = []
    for (i, k), (_, pick) in found.items():
        begin, cut = draw.begins(R[i]["way"][0][1]), draw.cut(L[i]); pieces = [(begin if q is None else q, line) for q, line in cut]
        tries += [(f"{R[i]['cable']} @ {i} {k} {m}", min(pieces, key=lambda p: np.linalg.norm(p[1] - x[len(x) // 2] , axis=1).min())[0], R[i]["d"] / 2, x.tolist()) for m, (*_, x) in enumerate(pick)]
    near = turning(tries); kept, points = {}, []      # and now one for each, those with the fewest places first; each keeps clear of the ones before it
    good = {e: [q for m, q in enumerate(pick) if near.get(f"{R[e[0]]['cable']} @ {e[0]} {e[1]} {m}", 9.0) > .1] for e, (_, pick) in found.items()}
    for e in sorted(good, key=lambda e: len(good[e])):
        r = R[e[0]]["d"] / 2
        def worse(q): return q[0] + sum(float(np.clip(r + o + .3 - cKDTree(x).query(q[4])[0], 0, None).sum()) for x, o in points if np.linalg.norm(x.mean(0) - q[4].mean(0)) < 45)
        if good[e]: q = min(good[e], key=worse); kept[e] = q; points.append((q[4], r))
    text = (lay.HERE / "spare.toml").read_text(encoding="utf-8").rstrip("\n"); rows, none = {}, {}
    for s, k in ends():
        n, end = s["cable"], s["ends"][k]
        if (e := (s["i"], k)) not in kept: none.setdefault(n, []).append(end); continue
        _, c, way, w, _ = kept[e]; y = L[e[0]]; u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(y, axis=0), axis=1))]; at = [round(float(np.interp(c, u, v)), 1) for v in y.T]
        rows.setdefault(n, []).append(f'{{ of = {s["n"]}, end = "{end}", mm = {found[e][0]:g}, at = {at}, out = {way.round(2).tolist()}, legs = {2 * w:.1f}, was = {lay.reaches(s, k, y, u):.0f} }}')
    text += "\n# each other cable, at every plug and lug: chosen by spare.py\n" + "\n".join(f'"{n}" = [\n    ' + ",\n    ".join(v) + ",\n]" for n, v in rows.items()) + "\n\n[none]\n# ends without room for one: such a piece is replaced, not repaired\n" + "\n".join(f'"{n}" = {json.dumps(sorted(set(v)), ensure_ascii=False)}' for n, v in none.items()) + "\n"
    (lay.HERE / "spare.toml").write_text(text, encoding="utf-8", newline="\n"); print(f"{len(kept)} bows, {sum(found[e][0] == LESS for e in kept)} of them of {LESS:g} mm; no room at {len(ends()) - len(kept)} ends:"); print(*(f"  {n}: {', '.join(sorted(set(v)))}" for n, v in none.items()), sep="\n")


if __name__ == "__main__": main()
