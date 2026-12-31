"""Arms made wrong on purpose, from the drawn solids: does the sum of CAD/edges.py hold, and is there anything it does not see?

Run by CAD/edges.py, which picks them: each has every error between two of its bodies at its limit, the worst way for one tight place, and all others at their limits too, any way.

Such an arm is put together from the drawn parts. Each stands where the errors before it put it. A part that sits on one joint and holds the next is cut in two half way, and each half
goes with its own seat: so its second seat is really shifted and leans. Then it goes through the same checks as the arm that is drawn:
  the place it was made for    how near the two things come, against what the sum says
  CAD/travel.py                each joint turned to its stop, and on as far as a runaway presses it: nothing else may meet on the way
  CAD/fit.py                   no two parts share space, every screw goes in, and a key reaches its head
Those read the arm through a few functions, above all solids.parts, solids.joints and bought.shapes. In the programs that work on a wrong arm these hand out that one, see stand_in().
"""

from __future__ import annotations

import math
import os
import pickle
import sys
import tempfile
from functools import lru_cache
from pathlib import Path

import numpy as np
from OCP.BRep import BRep_Builder
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.TopoDS import TopoDS_Compound

import edges
import fit
import screws
import solids
import tolerance as T
import travel

sys.path.append(str(solids.REPO / "sim"))
import dynamics  # noqa: E402
from workers import side_by_side  # noqa: E402

AGREE = 0.05                # mm, or degrees at a stop, by which the solids may differ from the sum
RINGS_APART = 0.65          # degrees by which the shoulder's two rings may be met one after the other: 0.59 mm at the worst (docs/accuracy.md allows 0.5, and the manual tries it)
HUGE = 2000.0
CUT = {"shoulder bracket": (np.array([0, 0, 144.0]), np.array([0, 0, 1.0]))}       # where it is cut in two: over the heads in its foot, under the shoulder joint's pocket. The others half way between their seats
WHOLE = ("forearm end wall", "J4")          # too thin to be cut: it goes with its seat on the forearm, and what J4's shifted ring shares with its pocket is not looked at


def made(place, luck):
    """The errors of the arm that is worst for one place of CAD/edges.py: a value for each way of each error of the chain."""
    out = []
    for k, e in enumerate(edges.chain()[0]):
        if e.name == "base":                                # the whole arm goes with these
            out.append(np.zeros(len(e.ways)))
        elif e.round_:
            way = luck.uniform(0, 2 * np.pi)
            out.append(e.most * np.array([np.cos(way), np.sin(way)]))
        else:
            out.append(e.most * luck.choice([-1.0, 1.0], len(e.ways)))
    for k, _, shares in place["each"]:
        e, far = edges.chain()[0][k], float(np.linalg.norm(shares))
        if far > 1e-9:
            out[k] = -place["way"] * e.most * (shares / far if e.round_ else np.where(shares < 0, -1.0, 1.0))
    return out


def stands(values):
    """For each number of errors before it, how a body stands: 4 x 4, in the zero pose."""
    out, joints = [np.eye(4)], solids.joints()
    for e, its in zip(edges.chain()[0], values):
        one = np.eye(4)
        for v, (shift, turn) in zip(its, e.ways):
            if turn is not None:
                one = one @ T.about(turn, e.at, float(v))
            else:
                one[:3, 3] += v * shift
        if e.kind == "the face on an output not flat":      # it stands on what is highest there, and does not sink into the output
            one[:3, 3] += joints[e.name]["axis"] * float(np.linalg.norm(its)) * T.SEATS[e.name][1] / 2
        out.append(out[-1] @ one)
    return out


def middle(shape):
    box = travel.bound(shape)
    return (np.array(box.CornerMin().Coord()) + box.CornerMax().Coord()) / 2


@lru_cache
def stand_in():
    """Once in each program: from here on whoever asks for the arm gets the wrong one."""
    values, more = pickle.loads(Path(os.environ["WRONG_ARM"]).read_bytes())
    (_, before, seat), at = edges.chain(), stands(values)
    parts, joints, shapes = solids.parts(), solids.joints(), solids.bought_items.shapes
    for n, s in parts.items():
        near, far = before.get(n), before.get(f"{n}, far end")
        if near is None:                                    # the base's posts, the lock's ring
            parts[n] = solids.placed(s, at[before[edges.frame(n, travel.LINK[n], middle(s), np.array([0, 0, 1.0]))[0]]][:3])
        elif far is None or n == WHOLE[0]:
            parts[n] = solids.placed(s, at[near][:3])
        else:
            a, b = seat[n], seat[f"{n}, far end"]
            (point, way), both, build = CUT.get(n, ((a + b) / 2, (b - a) / np.linalg.norm(b - a))), TopoDS_Compound(), BRep_Builder()
            build.MakeCompound(both)
            for end, side in ((near, -1), (far, 1)):
                half = solids.cylinder(point, point + side * HUGE * way, 2 * HUGE)
                build.Add(both, solids.placed(BRepAlgoAPI_Common(s, half).Shape(), at[end][:3]))
            parts[n] = both
    for n, j in joints.items():
        body, output = at[before[f"{n}'s body"]], at[before[f"{n}'s output"]]
        go = lambda m, p: (m @ [*p, 1.0])[:3]
        joints[n] = dict(j, face=go(output, j["face"]), axis=body[:3, :3] @ j["axis"], ring=go(body, j["ring"]), rear=go(body, j["rear"]))

    def moved(fitted=()):
        out = []
        for s in shapes(fitted):
            if s["kind"] in ("wire", "strip") or solids.bought_items.is_wire(s["name"]):     # they bend
                continue
            link = 0 if s["on"] == "bench" else int(s["on"][1])
            middle = np.mean(s["ends"], axis=0) if "ends" in s else np.array(s["at"], float)
            m = at[before[edges.frame(s["name"], link, middle, np.array([0, 0, 1.0]))[0]]].copy()
            m[:3, 3] += more.get(s["name"], 0.0)
            put = lambda p, m=m: (m @ [*p, 1.0])[:3]
            out.append(dict(s, drawn=(s, m[:3]), **{k: put(s[k]) for k in ("at", "sensor") if k in s}, **({"ends": tuple(put(p) for p in s["ends"])} if "ends" in s else {}), **({"axes": m[:3, :3] @ s["axes"]} if "axes" in s else {})))
        return out
    heads, pieces_of = travel.heads, solids.pieces_of

    def aside():
        return [(n, link, solids.moved(s, more[n]) if n in more else s) for n, link, s in heads()]
    solids.parts, solids.joints, solids.bought_items.shapes, travel.heads = lambda: dict(parts), lambda: {n: dict(j) for n, j in joints.items()}, moved, aside
    solids.pieces_of = lambda s: [solids.placed(p, s["drawn"][1]) for p in pieces_of(s["drawn"][0])]
    travel.CLEAR, travel.TOGETHER = 0.0, RINGS_APART        # the errors may use up the air at the end of a joint's way


def turn(job):
    stand_in()
    return travel.sweep(job)


def share(k):
    """Pockets and rims are drawn with no air round the joints. They may have some, and each joint lies against one side of it: so here its ring and J1's output are thinner by that much."""
    stand_in()
    as_wide = solids.joints
    less = lambda n, spec: dict(spec, ring_d=spec["ring_d"] - T.FIT - T.RING[n], out_d=spec["out_d"] - (T.FIT + T.OUTPUT) * (n == "J1"))
    solids.joints = lambda: {n: dict(j, spec=less(n, j["spec"])) for n, j in as_wide().items()}
    try:
        return fit.overlap((k, 4))
    finally:
        solids.joints = as_wide


def screw(i):
    stand_in()
    return fit.screw_group(i)


def near(names, turned):
    """mm between two things of the wrong arm, a joint turned as the sum has it or up to 2 degrees more or less, but no further than the sum goes."""
    stand_in()
    joints, best = solids.joints(), math.inf
    all_ = [(n, link, s) for n, link, s in edges.drawn() if n in names]
    a, b = ([(link, s) for n, link, s in all_ if n == name] for name in names)
    joint, up = joints[turned[0]] if turned else None, turned and turned[0] == "J3"
    if up:
        a, b = ([(link, travel.turned(s, joints["J2"], -90) if link >= 2 else s) for link, s in its] for its in (a, b))
        joint = travel.upright(joints)
    for more in np.linspace(-2, 2, 17) if turned else (0.0,):
        if turned and abs(turned[1] + more) > turned[2] + 1e-6:
            continue
        go = lambda link, s: travel.turned(s, joint, turned[1] + more) if turned and link >= int(turned[0][1]) else s
        one, two = ([go(*its) for its in side] for side in (a, b))
        best = min([best, *(edges.closest(p, q)[0] for p in one for q in two)])
    return best


def tried(arms, squeezed):
    """Each arm through the checks: how many of them find something. arms = [(what it is made for, the place)]."""
    bad = 0
    for i, (what, place) in enumerate(arms):
        values, more, meant = made(place, np.random.default_rng(100 + i)), {}, sum(b for _, b, _ in place["each"])
        for name, by, mm in place["more"]:
            more[name], meant = more.get(name, 0) + by * mm, meant + mm
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
            file = Path(folder) / "arm.pickle"
            file.write_bytes(pickle.dumps((values, more)))
            os.environ["WRONG_ARM"] = str(file)
            with side_by_side(6) as pool:
                there = pool.submit(near, place["what"], place.get("turned")) if "stop" not in place else None
                turns, shared, going = [pool.submit(turn, (f"J{k}", s, squeezed.get(f"J{k}", 0))) for k in range(1, 7) for s in (1, -1)], [pool.submit(share, k) for k in range(4)], [pool.submit(screw, k) for k in range(len(screws.SCREWS))]
                found, stops = [], {}
                for f in turns:
                    name, sign, limit, stop, _, other, *_ = f.result()
                    stops[name, sign] = stop, limit
                    if other:
                        found.append(f"{other[1]} at {name} {sign * other[0]:+.1f}°")
                    if stop and stop < limit + 1.0:
                        found.append(f"{name}'s stop is met {stop - limit:.1f}° past its limit")
                found += [f"{a} and {b} share {v} mm³" for f in shared for a, b, v in f.result() if {a, b} != set(WHOLE)]
                for f in going:
                    name, _, count, holes, blocked = f.result()
                    found += [f"{name}: {holes} holes, {count} screws"] * (holes != count) + [f"{name}: {w}, {', '.join(by)} in the way at {p}" for w, by, p in blocked]
                if there is None:
                    name, sign, _ = place["stop"]
                    is_, says = stops[name, sign][0] - stops[name, sign][1] - travel.PAST, place["air"] - meant
                else:
                    is_, says = there.result(), place["air"] - meant
            del os.environ["WRONG_ARM"]
        if abs(is_ - max(says, 0.0 if there is not None else -math.inf)) > AGREE * (1 if there is not None else 4):
            found.append("the sum is wrong there")
        bad += bool(found)
        unit = "mm" if there is not None else "°"
        print(f"  {'FAIL' if found else 'pass'}  worst for {what}: {is_:.2f} {unit} left there by the solids, {says:.2f} by the sum" + "".join(f"\n          {w}" for w in found), flush=True)
    return bad
