"""Does a wire stay clear when a joint turns? Each joint alone through its whole travel, the wires of both sections stiff as they lie: how they are shown in a film, and close to how they are in the arm, where a wire only gives
between a joint's two holds. The other joints stay as drawn, but for the elbow: it turns with the upper arm upright, as in CAD/travel.py. Poses with several joints turned are not looked at.

No steps from angle to angle. What turns keeps its height along the axis and its distance from it. So wherever a wire and a surface have both of these alike, they meet, at an angle that follows from where they are now.
"""
from __future__ import annotations
import json, math, os, sys
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")       # before numpy: each worker would reserve 1.5 GB for threads that find nothing to do
import numpy as np
from scipy.spatial import cKDTree
import draw, lay

CLEAR = .5                              # mm that what passes a wire has to keep from it, as CAD/travel.py asks of everything else. Of the skin more is asked: asked()
FINE, LOOK = 1.0, 3.0                   # mm between two points on a surface; how near a passing thing is still told


@lru_cache
def asked(what):
    """mm that this thing has to stay away from a wire: the printed skin what its own rule asks of all that turns past it, everything else CLEAR."""
    if not what.startswith("skin, "): return CLEAR
    if (skin := str(lay.REPO / "CAD" / "skin")) not in sys.path: sys.path.append(skin)
    from try_skin import AIR
    return AIR


@lru_cache
def joints():
    return list(lay.solids.joints().values())


@lru_cache
def wires():
    """The laid wires in their pieces: [(cable, section, half its thickness, points)]; and what is wrong with where they are cut."""
    laid, out, bad, deep, turns = json.loads((lay.HERE / "laid.json").read_text(encoding="utf-8")), [], [], [], {}
    for s in lay.ropes():
        n = s["cable"]; w = laid[n]["wires"][turns.setdefault(n, 0)]; turns[n] += 1; drawn = list(dict.fromkeys(0 if on == "bench" else int(on[1]) for _, on, _ in s["way"]))
        pieces = [(draw.begins(s["way"][0][1]) if k is None else k, line) for k, line in draw.cut(lay.curve(w["way"])[0][::2])]
        if [k for k, _ in pieces] != drawn: bad.append(f"{n}: is cut into the sections {[draw.SECTIONS[k][0] for k, _ in pieces]}, its drawn way goes through {[draw.SECTIONS[k][0] for k in drawn]}")
        for (k, line), (m, _) in zip(pieces, pieces[1:]):
            j = min(k, m); (middle, axis), v = draw.BORES[j], line[-1] - draw.BORES[j][0]; off = np.linalg.norm(v - (v @ axis) * axis); deep.append((j, off, n))
            if off + w["thick"] / 2 > joints()[j]["spec"]["bore_d"] / 2 + lay.PART: bad.append(f"{n}: is cut {off:.1f} mm from J{j + 1}'s axis, outside its bore")
        for k, line in pieces:
            u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]; at = np.linspace(0, u[-1], max(2, int(u[-1] * 2) + 1))
            out.append((n, k, w["thick"] / 2, np.column_stack([np.interp(at, u, q) for q in line.T])))
    return out, bad, deep


def turned(joint, degrees, x):
    v, e, c, s = x - joint["face"], joint["axis"], math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    return joint["face"] + v * c + np.cross(e, v) * s + np.outer(v @ e, e) * (1 - c)


def _round(k, x):
    """Along a joint's axis, from it, and round it."""
    (p, e), v = draw.BORES[k], None; v = x - p; a = lay.unit(np.cross(e, (1, 0, 0) if abs(e[0]) < .9 else (0, 1, 0))); q, r = v @ a, v @ np.cross(e, a)
    return v @ e, np.hypot(q, r), np.arctan2(r, q)


def _set(k, section, x):
    """Where a section is while joint k turns."""
    return turned(joints()[1], 90, x) if k == 2 and section <= 1 else x


@lru_cache
def _sides(k):
    """The wires before joint k and those behind it: their points round its axis, half their thickness, their names."""
    out = []
    for behind in (False, True):
        mine = [(n, r, _set(k, s, line)) for n, s, r, line in wires()[0] if (s > k) == behind]; x = np.vstack([q for _, _, q in mine]); own = np.repeat(np.arange(len(mine)), [len(q) for _, _, q in mine])
        z, r, f = _round(k, x); out.append((cKDTree(np.column_stack([z, r])), z, r, f, np.array([q for _, q, _ in mine])[own], own, [n for n, _, _ in mine], x))
    return out


def past(k, behind, x, thick=None):
    """How near these points, which belong to the other side of joint k, come to the wires before (behind) it: for each meeting nearer than LOOK the mm between them, the degrees, the wire's point and which point."""
    (tree, z, r, f, half, own, names, _), (low, high), (zz, rr, ff) = _sides(k)[behind], joints()[k]["limit"], _round(k, x); reach = half.max() + LOOK
    some = np.flatnonzero(np.isfinite(tree.query(np.column_stack([zz, rr]), distance_upper_bound=reach)[0])); near = tree.query_ball_point(np.column_stack([zz, rr])[some], reach)
    j = np.repeat(some, [len(q) for q in near]).astype(int); i = np.array([v for q in near for v in q], int)
    # the angle at which both are at the same place round the axis, or the end of the travel that is nearest to it
    at = np.degrees(f[i] - ff[j]) * (-1 if behind else 1); middle = (low + high) / 2; at = (at - middle + 180) % 360 - 180 + middle; to = np.clip(at, low, high)
    far = np.sqrt((z[i] - zz[j]) ** 2 + r[i] ** 2 + rr[j] ** 2 - 2 * r[i] * rr[j] * np.cos(np.radians(at - to))) - half[i]
    return far, to, i, j


def spots(corners, three):
    """Points strewn over every triangle, FINE apart."""
    a, b, c = (corners[three[:, k]] for k in range(3)); parts = np.maximum(1, np.ceil(np.max([np.linalg.norm(q - p, axis=1) for p, q in ((a, b), (b, c), (c, a))], axis=0) / FINE)).astype(int); out = []
    for m in np.unique(parts):
        t = np.flatnonzero(parts == m); i, j = np.meshgrid(np.arange(m + 1), np.arange(m + 1), indexing="ij"); w = np.column_stack([i[i + j <= m], j[i + j <= m]]) / m
        for t in np.array_split(t, max(1, len(t) * len(w) // 2000000)): out.append((a[t][:, None] + w[:, :1] * (b - a)[t][:, None] + w[:, 1:] * (c - a)[t][:, None]).reshape(-1, 3))
    x = np.vstack(out); return x[np.unique((x / FINE * 2).round().astype(int), axis=0, return_index=True)[1]]


def _least(k, section, name, x, thick=0.0):
    """The nearest that these points come to each wire of the other side of joint k: {(k, cable, name): (mm, degrees, where)}."""
    behind = section <= k; far, to, i, _ = past(k, behind, _set(k, section, x)); side = _sides(k)[behind]; own, out = side[5][i], {}
    by = np.lexsort((far, own))
    for m in by[np.unique(own[by], return_index=True)[1]]:
        key, mm = (k, side[6][own[m]], name), float(far[m]) - thick
        if key not in out or mm < out[key][0]: out[key] = (mm, float(to[m]), side[7][i[m]].round().tolist())
    return out


def _one(job):
    which, of = job; found = []
    for name, solid, section in lay._once()[3][which::of]:
        corners, three = lay.mesh(solid, .15)
        if len(three):
            x = spots(corners, three); found += [_least(k, section, name, x) for k, j in enumerate(joints()) if name != j["name"]]       # a joint is round about its own axis: turning it changes nothing
    return found


def passing():
    """What passes each wire, nearest first: [(mm between them, joint, degrees, cable, what, the wire's place)]. A joint's bore is left out for wire against wire: there they are twisted, not stiff."""
    with ProcessPoolExecutor(8) as pool: found = [d for rows in pool.map(_one, [(q, 24) for q in range(24)]) for d in rows]
    for k, j in enumerate(joints()):
        inside = lambda x: (np.abs(_round(k, x)[0]) < np.linalg.norm(j["face"] - j["rear"]) / 2) & (_round(k, x)[1] < 8)
        found += [_least(k, section, n, line[~inside(line)], half) for n, section, half, line in wires()[0] if section > k and (~inside(line)).any()]
    out = {}
    for d in found:
        for key, v in d.items(): out[key] = min(v, out.get(key, v))
    return sorted((mm, f"J{k + 1}", at, n, what, where) for (k, n, what), (mm, at, where) in out.items() if mm < LOOK)


if __name__ == "__main__":
    for mm, joint, at, n, what, where in passing(): print(f"{mm:5.1f} mm  {joint} at {at:4.0f} deg  {n}, at {where}  past  {what}")
