"""The holds beside the joints' bores. A wire that goes through a joint is tied down in the hold before it and in the one behind it, by both ties of each: so it twists between the two and pulls on no plug."""
from __future__ import annotations
import sys
from functools import lru_cache
from pathlib import Path
import numpy as np
REPO = next(p for p in Path(__file__).resolve().parents if (p / "arm" / "cables.toml").exists())
sys.path[:0] = [str(REPO / "CAD"), str(REPO / "arm")]
import harness as H, solids, wiring  # noqa: E402

SPREAD = 2.2                            # mm from the middle of a hold to its two ties, where CAD/carriers/try_carriers.py does not list them: the T board's carrier
OUT = 5.0                               # mm that a wire which turns round behind a hold goes on past the far tie
PAST = {"wire clamp, J5's back": (0.0, 7.4, 3.0)}      # holds with no room for the cables that end at their joint: so many mm from the middle of the groove these are laid past it
OWN = {("J1", "shoulder camera's"): ("wire saddle, shoulder bracket, tail", "foot of the shoulder's T board carrier", [(3.6, -45.0, 143.4), (3.6, -48.0, 143.4)])}
# cables for which a hold has no room get a tie of their own behind the joint: {(joint, how they are named): (that hold, what the tie goes round, where they lie at the tie's two edges)}
# where the wires lie in a row side by side, not in a groove: which way the row goes, which way is up from what they lie on, how far its floor is from the middle that grips() gives, how wide and high it may be, how far on it lies so, and the row's places from one side to the other:
# in each the ropes (cable, the how-many-eth of it) from the floor up
ROW = {"wire strap, wrist bracket 1, ties": dict(across=(0, 0, 1), up=(1, 0, 0), floor=-1.15, wide=17.6, high=3.8, lies=30.0, places=[
    [("48 V, to J5", 0)], [("24 V, to the tool", 0)], [("wrist camera's 5 V", 0), ("wrist camera's USB", 0)], [("CAN, to the tool", 0), ("tool present", 0)], [("24 V, to the tool", 1)],
    [("CAN B, J4 to J5", 0), ("wrist camera's trigger", 0)], [("safety line, J4 to J5", 0), ("zero of the tool's CAN", 0)], [("earth, to the wrist bracket 1", 0)], [("48 V, to J5", 1)]])}
unit = lambda v: v / max(np.linalg.norm(v), 1e-12)


def sampled(p, h=1.5):
    """The same line in even steps of about h mm."""
    seg = np.linalg.norm(np.diff(p, axis=0), axis=1); keep = np.r_[True, seg > 1e-6]; p = p[keep]
    far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; n = max(8, int(round(far[-1] / h)))
    t = np.linspace(0, far[-1], n + 1); return np.column_stack([np.interp(t, far, p[:, k]) for k in range(3)])


@lru_cache
def bores():
    """{joint: (the middle of its bore, its axis)}"""
    return {n: ((j["face"] + j["rear"]) / 2, j["axis"]) for n, j in solids.joints().items()}


@lru_cache
def grips():
    """{joint: [the hold before it, the hold behind it]}, each (its name, [the middle of its groove at the tie nearer to the joint, and at the other]). The contact block holds by itself and is left out."""
    here = REPO / "CAD" / "carriers"
    if str(here) not in sys.path: sys.path.append(str(here))
    from try_carriers import HOLDS
    ties = [(np.array(at, float), np.array(along, float), np.array(line, float)) for _, _, line, _, of in HOLDS.values() for at, _, along in of]; out = {}
    for joint, names in wiring.load()["bore"].items():
        middle, axis = bores()[joint]; out[joint] = []
        for n in names:
            if n == "contact block": continue
            box = np.array(_boxes()[n]["at"], float); near = [t for t in ties if np.linalg.norm(t[0] - box) < 15]; mine = []
            for at, along, line in near:            # where the groove crosses this tie's plane; on the joint's axis where that table draws its line past another end of the same print
                q = sampled(line, .1); q = q[(np.abs((q - at) @ along) * 5 + np.linalg.norm(q - at, axis=1)).argmin()]
                mine.append(q if np.linalg.norm(q - at) < 12 else middle + axis * ((at - middle) @ axis))
            if not mine: on = middle + axis * ((box - middle) @ axis); mine = [on - SPREAD * axis, on + SPREAD * axis]
            mine.sort(key=lambda p: np.linalg.norm(p - middle)); out[joint].append((n, [mine[0], mine[-1]]))
    return out


@lru_cache
def _boxes():
    return H.outlines()


def in_rows(thick):
    """Each rope's place in the holds where they lie in a row, beside the middle: {(cable, the how-many-eth of it): {hold: mm across, mm up}}; `thick` = {rope: mm}."""
    out = {}
    for hold, row in ROW.items():
        wide = [max(thick[q] for q in at) for at in row["places"]]; z = -sum(wide) / 2
        for w, at in zip(wide, row["places"]):
            up = row["floor"]
            for q in at: out.setdefault(q, {})[hold] = (z + w / 2, up + thick[q] / 2); up += thick[q]
            z += w
    return out


def of(joint, cable, places={}):
    """The holds of this joint that this cable goes through, each with the rope's own place in it."""
    shift = {n: a * np.array(ROW[n]["across"], float) + u * np.array(ROW[n]["up"], float) for n, (a, u) in places.items()}
    own = {hold: (on, [np.array(q) for q in at]) for (j, k), (hold, on, at) in OWN.items() if j == joint and cable.startswith(k)}
    return [own.get(n) or (n, [q + shift.get(n, 0) for q in g]) for n, g in grips()[joint]]


def passed(links):
    """The joints between the first and the last of these links."""
    k = [H.LINKS.index(q) for q in links]; return [f"J{i}" for i in range(min(k) + 1, max(k) + 1)]


def _outward(P, i, c, back):
    """The way from the middle of a bore outwards, on the one side or the other."""
    return [c, *(P[i::-1] if back else P[i + 1:])]


def _by(Q, grip):
    """The way outwards from a bore, led past the near tie and then the far one of a hold."""
    near, far = grip; q = sampled(np.array(Q), .5); far_off = np.arange(len(q)) * .5
    d1, d2 = (np.where(far_off < 170, np.linalg.norm(q - g, axis=1), 99) for g in (near, far)); a, b = int(d1.argmin()), int(d2.argmin())
    if d1[a] < 1.6 and d2[b] < 1.6 and b > a: return Q
    # up to where it comes nearest to the hold as before, then past both ties, and on from there
    at = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.array(Q), axis=0), axis=1))]; here = a * .5
    first = [p for p, s in zip(Q, at) if s < here - 6 and np.linalg.norm(p - near) > 6] or [Q[0]]; rest = [p for p, s in zip(Q, at) if s > here + .5 and min(np.linalg.norm(p - near), np.linalg.norm(p - far)) > 7]
    turn = [far + unit(far - near) * OUT] if rest and unit(rest[0] - far) @ unit(far - near) < .5 else []
    return [*first, near, far, *turn, *rest]


def led(P, links, cable, places={}):
    """A way through all the holds that it has to pass."""
    P = [np.array(p, float) for p in P]
    for joint in passed(links):
        middle, axis = bores()[joint]; q = np.array(P); d = (q - middle) @ axis; hit = []
        for i in range(len(q) - 1):
            if (d[i] < 0) != (d[i + 1] < 0): c = q[i] + (q[i + 1] - q[i]) * d[i] / (d[i] - d[i + 1]); hit.append((np.linalg.norm(c - middle), i, c))
        if not hit or min(hit)[0] > 12: continue                      # it is not drawn through this bore
        _, i, c = min(hit, key=lambda h: h[0]); sides = [_outward(P, i, c, True), _outward(P, i, c, False)]
        for name, grip in of(joint, cable, places):
            k = min((0, 1), key=lambda k: min(np.linalg.norm(sampled(np.array(sides[k]), 1.0)[:170] - grip[0], axis=1)))
            if name in places:                      # and on beside each other, as long as the row lies
                go, far, z = unit(grip[1] - grip[0]), dict(grips()[joint])[name][1], np.array(ROW[name]["across"], float)
                sides[k] = [q + z * places[name][0] if 0 < (q - far) @ go < ROW[name]["lies"] and np.linalg.norm(q - far - go * ((q - far) @ go)) < 6 else q for q in sides[k]]
            sides[k] = _by(sides[k], grip)
        P = [*sides[0][:0:-1], *sides[1][1:]]
    return P


def beside(P, links):
    """What only ends at a joint does not go through its hold. Where the groove is full, it is laid past it."""
    through = {n for j in passed(links) for n, _ in grips()[j]}
    for joint, name in ((j, n) for j, of_it in grips().items() for n, _ in of_it if n in PAST and n not in through):
        near, far = dict(grips()[joint])[name]; along, v = unit(far - near), np.array(PAST[name]); q = sampled(np.array(P), 1.0)
        if np.linalg.norm(q - near, axis=1).min() > 9: continue
        put = []
        for g in (near, far):                       # on which bit of the way it comes past this tie, and how far along that
            f = [float(np.clip((g - a) @ (b - a) / max((b - a) @ (b - a), 1e-9), 0, 1)) for a, b in zip(P, P[1:])]; i = int(np.argmin([np.linalg.norm(a + k * (b - a) - g) for k, a, b in zip(f, P, P[1:])])); put.append((i + f[i], g + v))
        lies = [abs((p - near) @ along) < 30 and np.linalg.norm(p - near - ((p - near) @ along) * along) < 3 for p in P]
        P = [p for _, p in sorted([(k, p + v if on else p) for k, (p, on) in enumerate(zip(P, lies))] + put, key=lambda q: q[0])]
    return P


def ties(P, links, cable, places={}):
    """[(joint, hold, tie)] for every tie that this way has to go through, as far as it is drawn through that joint's bore."""
    out, line = [], sampled(np.array(P, float), 1.0)
    for joint in passed(links):
        middle, axis = bores()[joint]; d = (line - middle) @ axis; near = np.linalg.norm(line - middle, axis=1) < 13
        if (near[1:] & ((d[:-1] < 0) != (d[1:] < 0))).any(): out += [(joint, name, k, *grip) for name, grip in of(joint, cable, places) for k in (0, 1)]
    return out


def in_row(line, hold, place, k, near, far, r):
    """Does a line cross the plane of this tie within the row's room?"""
    row = ROW[hold]; across, up = (np.array(row[q], float) for q in ("across", "up")); at = (near, far)[k] - place[0] * across - place[1] * up; along = unit(far - near); s = (line - at) @ along
    q = np.flatnonzero((s[:-1] <= 0) != (s[1:] <= 0)); q = line[np.r_[q, q + 1]] - at
    return bool((np.abs(q @ across) + r <= row["wide"] / 2).any() and ((np.abs(q @ across) + r <= row["wide"] / 2) & (q @ up - row["floor"] + r <= row["high"])).any())


def off(line, k, near, far):
    """How far from the middle of its groove a line crosses the plane of a hold's tie, the near one or the far one; 99 where it does not cross it."""
    along, at = unit(far - near), (near, far)[k]; s = (line - at) @ along; q = np.flatnonzero((s[:-1] <= 0) != (s[1:] <= 0)); q = np.r_[q, q + 1]
    return float(min(np.linalg.norm(line[q] - at, axis=1), default=99.0))


def box(hold): return np.array(_boxes()[hold]["at"], float)


def strange(line, links):
    """The full holds in whose groove a line lies though it does not go through their joint."""
    through = {n for j in passed(links) for n, _ in grips()[j]}
    return [n for of_it in grips().values() for n, g in of_it if n in PAST and n not in through and max(off(line, k, *g) for k in (0, 1)) < 4.5]
