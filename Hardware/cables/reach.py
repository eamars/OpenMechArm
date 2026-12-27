"""Can each wire be plugged in while the piece that it hangs on is still in the hand? A piece of the skin comes with its lights and its fan, and their plugs go in before it is screwed on.

The step that takes such a piece says how far beside its place it is held: "held some 70 mm" in its words, or else where its `way` in arm/order.toml begins. From there its wires have to reach their socket. They begin at the first cable tie on the piece, as the rest is tied to it
already; TURNS is what the bends at both ends and two fingers need. Where a plug lies in the wires, both of its halves count.
"""
from __future__ import annotations
import re, sys
from fnmatch import fnmatchcase
from functools import lru_cache
import numpy as np
import lay

TURNS = 20.0                            # mm
AT_A_TIE = 5.0                          # mm from an eye within which a wire is tied there


@lru_cache
def ties():
    """The eyes for cable ties in the skin, each at the middle of the wire that is tied there: (section, place)."""
    trials = str(lay.REPO / "CAD" / "trials")
    if trials not in sys.path: sys.path.append(trials)
    import outside
    f = outside.kf; walls = [("base", f.base_wall(a, z), x) for a, x, z in f.G_TIES] + [(n, w, 0.0) for n, of in (("shoulder", f.shoulder_ties), ("upper arm", f.body_ties), ("forearm", f.fore_ties)) for w in of()]
    return [(n, np.array(w.point(x, -.5, f.WALL + 7.2), float)) for n, w, x in walls]


@lru_cache
def pieces():
    """The pieces of the skin that are put together at the table and then taken to the arm: [(its name, what is on it, how far beside its place it is held)]."""
    steps = lay.H.order._order()["step"]; out = []
    for s in steps:
        for name in s.get("takes", []):
            way = s.get("way", {}).get(name)
            adds = [a for q in steps if q.get("apart") == name for a in q.get("adds", [])]
            if way and any(a.startswith("skin, ") for a in adds): out.append((name, adds, held(np.array(way, float).reshape(-1, 3), s["do"])))
    return out


def held(way, words):
    """Where on its way, from its place outwards, the piece is held."""
    said = re.search(r"held some (\d+) mm", words); left = float(said[1]) if said else np.inf; at = np.zeros(3)
    for q in way: far = min(np.linalg.norm(q), left); at = at + lay.unit(q) * far; left -= far
    return at


def on(thing, adds):
    return any(fnmatchcase(lay.H.owner(thing), a) for a in adds)


def rows(laid):
    """[(cable, piece, mm that hang free, mm that are needed)] for each wire from the arm to a thing on a piece."""
    H, out = lay.H.harness(), []
    for n, c in laid.items():
        for name, adds, off in pieces():
            there = [on(e, adds) for e in H[n]["ends"]]
            if sum(there) != 1: continue
            far = there.index(True); y, _, u = lay.curve(np.array(c["wires"][0]["way"])); y, u = (y, u) if far else (y[::-1], u[-1] - u[::-1])
            # a plug between: its other half and the wires on from it hang on the piece
            on_from = next((m for m in laid if "plug" in H[n]["ends"][far] and m != n and H[n]["ends"][far] in H[m]["ends"]), None); tail = 0.0; start = y[-1]
            if on_from:
                z = np.array(laid[on_from]["wires"][0]["way"]); z = z if H[on_from]["ends"][0] != H[n]["ends"][far] else z[::-1]; start = z[0]; tail = float(np.linalg.norm(np.diff(z, axis=0), axis=1).sum()) + max(lay.SHAPES[H[n]["ends"][far]]["size"])
                free = u[-1]
            else:
                tied = [(float(u[d.argmin()]), t) for _, t in ties() if (d := np.linalg.norm(y - t, axis=1)).min() < AT_A_TIE]; free, start = min(tied, key=lambda q: q[0]) if tied else (float(u[-1]), start)
            out.append((n, name, free + tail, float(np.linalg.norm(start + off - y[0])) + TURNS))
    return out


def short(laid):
    return [f"{n}: {need - free:.0f} mm too short to be plugged in while the {piece} is held beside its place" for n, piece, free, need in rows(laid) if free < need]
