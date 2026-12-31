"""How hard is each metal part to machine? Judged here, from the guides JLCPCB and PCBWay publish.

Run:  python CAD/machining.py          (well under a minute)

Read from the STEP files. For a 3-axis mill, every part gets a tier. The rule behind it: "Rules for machining" in docs/mechanics.md.

  A   cut from one side, inside corners of radius depth / 3 or more (PCBWay): a flat plate as thick as the one on sale, screwed down through its own holes
  B   two sides, or corners down to depth / 10 + 0.5 mm (JLC): what a vice holds, as what it held comes off from the other side
  C   three sides; needs a written reason in REASONS. A fourth only for a part the owner named: FOUR_SIDES
  D   more sides, tighter corners, or a place no cutter or drill reaches; not allowed

The sides a part is cut from are written in SETUPS, and the tier follows that plan. The shapes are read to check it: a side is needed
when some face can only be cut from there, and a hole counts from a side only if a standard drill gets there with its holder clear of
the part. Flat faces on the outside of the block do not show that way, so a seat that has to be cut flat is planned by hand: a plan
may have more sides than the shapes ask for, never fewer. Square inside corners are found too, and thin metal
between any two cuts, on the turned and sawn parts as well. Then each part is cut out of its block in simulation (mill.py), from the sides in SETUPS, by four end mills
no longer than JLC's: what they cannot reach may only be a corner that comes out a little rounder, clear of everything else.
Not looked at: number of tools, fits; and how a part is held, which CAD/cam.py checks with real tool paths (docs/making.md).
The base's and the tool holders' posts are turned, not milled. The lock ring is steel, the rest aluminium.
"""

from __future__ import annotations

import os
import sys
from itertools import combinations
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")                     # else each program reserves 1.5 GB for threads it has no use for
import numpy as np  # noqa: E402
from scipy.spatial import cKDTree  # noqa: E402

import dims
import mill
import solids
from workers import side_by_side            # arm/workers.py: solids knows the way there

# flat outside faces that stay as the plate was supplied: the drawing says so, and no cutter has to reach them. Never a face that a joint's
# output sits on: rolled plate is not flat enough for that (docs/accuracy.md)
SUPPLIED = {"base plate": ["+z", "-z"], "base top": ["+z", "-z"], "shoulder bracket": ["+y"], "upper arm": ["+y"],
            "forearm": ["-y"], "holder foot": ["+z", "-z"], "lock ring": ["+x"], "tool plate": ["+x"], "switch bridge": ["+x", "-x"], "probe foot": ["+z", "-z"]}
# the sides each is cut from, in this order
SETUPS = {"base plate": ["-z"], "base top": ["-z"], "shoulder bracket": ["+y", "-y", "-z"], "upper arm": ["+y", "-y"], "forearm": ["-y", "+y", "+x"],
          "forearm end wall": ["-x", "+x"], "wrist bracket 1": ["+x", "-y", "-x"], "wrist bracket 2": ["-y", "+y", "+x", "-x"], "tool flange": ["+x", "-x"],
          "lock ring": ["-x"], "tool plate": ["-x"], "holder plate": ["+z", "-z"], "holder foot": ["-z"], "switch bridge": ["+x"],
          "probe foot": ["+z", "-y"]}
# a fourth side, where the owner allowed it, and why
FOUR_SIDES = {"wrist bracket 2": "the owner keeps all eight of J6's screws, and how the part is cut is the shop's (2026-12-24)"}
LUMP, INSIDE = 150.0, 10.0          # mm³: the most that may stay standing in one place, and in the way of another part or a joint
REASONS = {
    "shoulder bracket": "behind: the shoulder joint's seat, the foot and its walls. Below: the rim that centres it on the base joint, the "
                        "stop's lug, the wires' slot and the foot's screws. The front: two screw holes that would lie 78 mm down from "
                        "behind, and with them the other holes, the heads' recesses, bore and outline with short tools",
    "upper arm": "the inner side, second: the pad on the shoulder joint's output, cut flat, the stop's key beside it and the elbow screws' recesses. "
                 "All else from the outer face",
    "forearm": "the fork's steps, the threads and the elbow screws' heads are cut from the inner face. The outer face, second: the seat on the "
               "elbow joint's output, cut flat. The end, third: six drilled holes for the wall across it",
    "forearm end wall": "J4's seat, the tongue and all holes from behind. The front, second: what the vice held is cut off flat",
    "holder plate": "all of its shape from above. The underside, second: what the vice held is cut off flat. It has no holes near its two "
                    "front arms to screw it down by while its outline is cut",
    "tool flange": "its back, second: the seat on J6's output, cut flat, and round the hub the room for the lock ring, with its three posts",
    "wrist bracket 1": "it is an angle: J4's output and J5's ring face two ways. J4's face, third: the seat itself, cut flat; "
                       "it is also the stock the vice holds while the rest is cut",
    "wrist bracket 2": "it is an angle: J5's output and J6's ring face two ways. The front, third: two of J6's eight screw holes, which lie "
                       "99 mm down from behind, and bore and face with short tools. J5's seat, a fourth: cut flat from below",
    "probe foot": "its outline, bore and four holes from the front, its back as the plate was supplied. From the side, second: the two threads that press the probe's shank",
}   # part: why it needs so many sides. Asked for from the third on; with two it helps whoever makes the part (CAD/sheet.py)
# (the base plate's cable hole gets a printed bush, the shoulder bracket's slot a printed saddle)
WIRE_HOLES = {"upper arm": dims.PHU20_CABLE_HOLE,
              "forearm": dims.ELBOW_CABLE_HOLE, "wrist bracket 1": dims.CABLE_HOLE, "wrist bracket 2": dims.CABLE_HOLE,
              "tool flange": dims.CABLE_HOLE}
THIN = 0.8                          # mm, the least metal between two cuts (JLC: 0.8 advised, 0.5 the limit)
MEANT_THIN = {
    "lock ring": (1, "a ridge 0.2 mm high and 2 long between the seat of a screw's head and the switch's bay. It goes as the edges are broken"),
}   # part: at how many places its metal may be thinner, and why
SLIT = 0.5                          # mm of metal round a pin's hole
HOLDER = 13.5                       # a drill's holder needs this much room beside a Ø3 drill, all round: an ER16 collet chuck, 28 mm across, and 1 mm of air, as CAD/cam.py counts just touching as a fault


def drill_reach(d):
    """How far a standard drill (jobber length, DIN 338) of this diameter stands out of its holder, 25 mm of it gripped."""
    return 5 + 11 * d


SIDES = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]
NAMES = ["+x", "-x", "+y", "-y", "+z", "-z"]


def stick_out(probe, hole, a, beyond):
    """How far a tool has to stand out of its holder to reach the bottom of this hole or corner from side a."""
    return hole["height"] + probe.beside(hole["at"] + a * hole["height"] / 2, a, hole["r"] + beyond)


def sides(shape, supplied=()):
    """(the fewest sides that reach every face, how many faces no side reaches). `supplied`: flat outside faces no cutter has to reach."""
    probe = solids.Probe(shape)
    pairs = [(f, probe.samples(f)) for f in solids.faces(shape)]
    holes, sampled = [probe.round(f) for f, s in pairs if s], [s for _, s in pairs if s]
    points = np.array([p for s in sampled for p, _ in s])
    low, high = points.min(0), points.max(0)
    needs, unreached = [], 0
    for hole, s in zip(holes, sampled):
        p, n = np.array([q[0] for q in s]), np.array([q[1] for q in s])
        k = int(np.argmax(np.abs(n[0])))
        flat = np.allclose(n, n[0], atol=1e-3) and abs(n[0][k]) > .999
        if flat and NAMES[2 * k + (n[0][k] < 0)] in supplied and np.allclose(p[:, k], (high if n[0][k] > 0 else low)[k], atol=.3):
            continue
        reach = set()
        for name, a in zip(NAMES, np.array(SIDES, float)):
            if (n @ a >= -.02).all() and all(probe.free(q + .08 * m + .02 * a, a) for q, m in s):
                if hole and hole["whole"] and stick_out(probe, hole, a, HOLDER) > drill_reach(2 * hole["r"]):
                    continue                    # a drill would have to be too long to stay clear of what stands beside it
                reach.add(name)
        if reach:
            needs.append(reach)
        else:
            unreached += 1
    for count in range(1, 7):
        for chosen in combinations(NAMES, count):
            if all(r & set(chosen) for r in needs):
                return list(chosen), unreached
    return list(NAMES), unreached


def corners(shape, cut_from):
    """The tightest inside corner standing along a cutter that can get into it: (tier it allows, radius, depth). A rounding that
    lies across every cutter is a rounded floor edge, for a ball cutter; whether one of its radius is long enough is not looked at."""
    worst = ("A", None, None)
    along = [np.array(SIDES[NAMES.index(s)], float) for s in cut_from]
    probe = solids.Probe(shape)
    for c in probe.rounds():
        seen = [a for a in along if abs(c["axis"] @ a) > .99 and probe.free(c["at"], a)]       # a side that looks into the corner
        if c["whole"] or c["height"] < 1.0 or not seen:
            continue
        r, deep = c["r"] + 1e-6, min(stick_out(probe, c, a, 0.0) for a in seen)
        tier = "A" if r >= deep / 3 else "B" if r >= deep / 10 + .5 else "D"
        if tier > worst[0] or worst[1] is None:
            worst = (tier, round(c["r"], 1), round(deep, 1))
    return worst


def square_corners(shape, cut_from):
    """Inside corners without any rounding that no cutter leaves: from every side that gets to them, both faces are
    walls, and a round cutter leaves its own radius between two walls. A wall that meets a floor or a slope is fine."""
    found, along = [], [np.array(SIDES[NAMES.index(s)], float) for s in cut_from]
    probe = solids.Probe(shape)
    for p, n1, n2, _ in probe.inside_edges():
        out = p + .3 * (n1 + n2)
        if not any(min(n1 @ a, n2 @ a) > -.02 and max(n1 @ a, n2 @ a) > .02 and probe.free(out, a) for a in along):
            found.append([round(float(c), 1) for c in p])
    return found


def halved(corners, step):
    """Triangles, halved across their longest side until none is longer than `step`: (their corners, which one each was part of)."""
    of, done = np.arange(len(corners)), []
    while len(corners):
        long = np.linalg.norm(corners[:, [1, 2, 0]] - corners, axis=2)
        k, small = long.argmax(1), long.max(1) <= step
        done.append((corners[small], of[small]))
        corners, of, k = corners[~small], of[~small], k[~small]
        a, b, c = (corners[np.arange(len(k)), (k + n) % 3] for n in range(3))
        m = (a + b) / 2
        corners, of = np.concatenate([np.stack([a, m, c], 1), np.stack([m, b, c], 1)]), np.concatenate([of, of])
    return np.concatenate([c for c, _ in done]), np.concatenate([o for _, o in done])


def thin_walls(shape):
    """Metal thinner than THIN between any two cuts: (how thick, where) for each place. A wall's two sides look away from each other,
    within 37 degrees: a blunt edge or a tip is none, but the slit that two holes leave which only just break into each other is one.
    Places are found on the skin's triangles, and measured there through the real shape."""
    step, fine, far = 1.0, .25, THIN + .15                          # mm: how close the first look is, and the second; what is looked at twice
    corners = mill.triangles(shape)
    out = np.cross(corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0])
    long = np.linalg.norm(out, axis=1)
    corners, out = corners[long > 2e-6], out[long > 2e-6] / long[long > 2e-6][:, None]
    bits, of = halved(corners, step)
    at, way = bits.mean(1), out[of]
    # one bit stands for all in a small cube that look the same way
    key = np.concatenate([np.floor((at - at.min(0)) / (.7 * step)), np.round(3 * way) + 3], 1).astype(np.int64)
    _, one, same = np.unique(key @ np.array([1 << 50, 1 << 37, 1 << 24, 256, 16, 1]), return_index=True, return_inverse=True)
    p, n = at[one], way[one]
    side, near = 1.5 * step, np.zeros(len(p), bool)
    reach, most = ((far / 2) ** 2 + side ** 2) ** .5, np.abs(n).argmax(1)
    for axis in range(3):
        for sign in (-1, 1):
            a, b = np.flatnonzero((most == axis) & (n[:, axis] * sign > 0)), np.flatnonzero(n[:, axis] * sign < -.02)
            if not len(a) or not len(b):
                continue
            tree, middle = cKDTree(p[b]), p[a] - n[a] * far / 2     # round the middle of the metal behind each: does anything there look the other way?
            some = np.isfinite(tree.query(middle, distance_upper_bound=reach)[0])
            for i, others in zip(a[some], tree.query_ball_point(middle[some], reach)):
                o = b[others]
                thick = (p[i] - p[o]) @ n[i]
                near[i] = ((n[o] @ n[i] < -.7) & (thick > -.1) & (thick < far)).any()
    if not near[same].any():
        return []
    bits, part = halved(bits[near[same]], fine)
    ray, hits = solids.IntCurvesFace_ShapeIntersector(), []
    ray.Load(shape, 1e-6)

    def looks(k):                                                   # which way out the metal is where the ray meets it
        q = solids.GeomLProp_SLProps(solids.BRep_Tool.Surface_s(ray.Face(k)), ray.UParameter(k), ray.VParameter(k), 1, 1e-6).Normal()
        return np.array([q.X(), q.Y(), q.Z()]) * (-1 if ray.Face(k).Orientation() == solids.TopAbs_REVERSED else 1)
    for q, m in zip(bits.mean(1), way[near[same]][part]):
        ray.Perform(solids.gp_Lin(solids.pnt(q + .1 * m), solids.direction(-m)), 0, THIN + .2)
        met = sorted((ray.WParameter(k), k) for k in range(1, ray.NbPnt() + 1))
        if len(met) > 1 and met[1][0] - met[0][0] < THIN - .01 and looks(met[0][1]) @ m > .8 and looks(met[1][1]) @ m < -.8:
            hits.append((met[1][0] - met[0][0], *q))
    left, found = np.array(sorted(hits)).reshape(-1, 4), []
    while len(left):                                                # what lies side by side is one place
        found.append((round(float(left[0, 0]), 2), [round(float(c), 1) for c in left[0, 1:]]))
        new, left = left[:1], left[1:]
        while len(new) and len(left):
            touching = cKDTree(new[:, 1:]).query(left[:, 1:])[0] < 2.5
            new, left = left[touching], left[~touching]
    return found


def open_pin_holes(shape):
    """Holes of a pin's size without metal all round them, and round ends of a pin's slot without metal round their half: (how wide, where)."""
    probe, whole = solids.Probe(shape), {}
    for h in probe.rounds():
        whole.setdefault((round(2 * h["r"], 1), *np.round(h["at"], 1) + 0.0), h | {"turn": 0.0})["turn"] += h["turn"]
    found = []
    for (d, *at), h in whole.items():
        if d in mill.PIN and h["turn"] > 3.0:
            u = np.cross(h["axis"], [1, 0, 0] if abs(h["axis"][0]) < .9 else [0, 1, 0])
            u /= np.linalg.norm(u)
            v = np.cross(h["axis"], u)
            metal = sum(probe.metal(h["at"] + (h["r"] + SLIT) * (np.cos(t) * u + np.sin(t) * v)) for t in np.radians(range(0, 360, 10)))
            if metal < (36 if h["turn"] > 6.2 else 17):     # a slot's end has metal round the half that faces away from the slot
                found.append((d, at))
    return found


def sharp_wire_holes(shape, d):
    """Open mouths of the wire hole (this diameter) whose edge is left sharp. A mouth that lies on a joint is not
    open: the joint's own bore is narrower."""
    probe, found = solids.Probe(shape), []
    for h in probe.rounds():
        if not h["whole"] or d is None or abs(2 * h["r"] - d) > .05:
            continue
        across = np.cross(h["axis"], [1, 0, 0] if abs(h["axis"][0]) < .9 else [0, 1, 0])
        for end in (1, -1):
            out = h["axis"] * end
            mouth = h["at"] + out * h["height"] / 2 + across / np.linalg.norm(across) * (h["r"] + .3)
            if any(abs((mouth - j["face"]) @ j["axis"]) < .1 for j in solids.joints().values()):
                continue
            if probe.metal(mouth - .1 * out) and not probe.metal(mouth + .1 * out):
                found.append(round(2 * h["r"], 1))
    return found


def judge(name, shape=None):
    shape = shape or (solids.parts() | solids.tool_parts())[name]
    s, unreached = sides(shape, SUPPLIED.get(name, ()))
    plan = SETUPS.get(name, s)
    corner, r, deep = corners(shape, plan)
    square = square_corners(shape, plan)
    if len(plan) > (4 if name in FOUR_SIDES else 3) or corner == "D" or unreached or square:
        tier = "D"
    elif len(plan) >= 3:
        tier = "C"
    elif len(plan) == 2 or corner == "B":
        tier = "B"
    else:
        tier = "A"
    return dict(name=name, tier=tier, sides=plan, needed=s, unreached=unreached, corner=(corner, r, deep), sharp=sharp_wire_holes(shape, WIRE_HOLES.get(name)),
                square=square, thin=thin_walls(shape), **{"open pins": open_pin_holes(shape)})


def left_standing(name):
    """What the cutters cannot reach and should: list of sentences."""
    parts = solids.parts() | solids.tool_parts()
    block = mill.Job(parts[name], skins=SUPPLIED.get(name, ()), name=name)
    block.cut(SETUPS[name])
    holder = name.startswith("holder")                      # a tool's holder is drawn in a frame of its own
    others = {n: [solids.Probe(s)] for n, s in parts.items() if n != name and n.startswith("holder") == holder and not n.endswith("cover")}
    if not holder:
        others |= {n: [solids.Probe(s) for two in solids.joint_shapes(j).values() for s in two] for n, j in solids.joints().items()}
    out = []
    for size, cells in block.lumps(INSIDE):
        some = cells[::max(1, len(cells) // 300)]
        where = f"{size:.0f} mm³ near {[round(float(v)) for v in cells.mean(0)]}"
        blocked = {n: size * sum(any(s.metal(p) for s in shapes) for p in some) / len(some) for n, shapes in others.items()}
        out += [f"{where}, {v:.0f} of it where {n} has to be" for n, v in blocked.items() if v > INSIDE]
        if size > LUMP:
            out.append(where)
    return out


def tray():
    """A pocketed plate with bevelled rims: one side, whatever its edges, and four square corners in its pocket that
    no cutter leaves. Tests the check itself."""
    from OCP.BRepFilletAPI import BRepFilletAPI_MakeChamfer
    from OCP.BRepAdaptor import BRepAdaptor_Curve
    from OCP.TopAbs import TopAbs_EDGE
    from OCP.TopExp import TopExp_Explorer
    from OCP.TopoDS import TopoDS
    plain = solids.cut(solids.box((0, 0, 0), (80, 60, 20)), solids.box((10, 10, 8), (70, 50, 21)))
    bevel, e, done = BRepFilletAPI_MakeChamfer(plain), TopExp_Explorer(plain, TopAbs_EDGE), set()
    while e.More():
        edge = TopoDS.Edge(e.Current())
        e.Next()
        c = BRepAdaptor_Curve(edge)
        p = c.Value((c.FirstParameter() + c.LastParameter()) / 2)
        key = (round(p.X(), 2), round(p.Y(), 2), round(p.Z(), 2))
        if abs(p.Z() - 20) < 1e-6 and key not in done:
            done.add(key)
            bevel.Add(1.0, edge)
    return bevel.Shape()


def job(name):
    if name == "tray":
        return "tray", len(sides(tray(), ["-z"])[0]), len(square_corners(tray(), ["+z"]))
    if name not in SETUPS:                                          # turned or sawn
        return dict(name=name, thin=thin_walls((solids.parts() | solids.tool_parts())[name]))
    return judge(name)


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    others = [Path(step).stem.replace("-", " ") for step in mill.TURNED + mill.SAWN]
    with side_by_side(6) as pool:
        cut = pool.map(left_standing, SETUPS)
        out = list(pool.map(job, ["tray", *SETUPS, *others]))
        left = dict(zip(SETUPS, cut))
    (_, tray_sides, tray_corners), all_ = out[0], out[1:]
    rows = all_[:len(SETUPS)]
    right = (tray_sides, tray_corners) == (1, 4)            # the four bevels over those corners do not count
    print(f"Tried on a test plate with one side and four square corners: found {tray_sides} and {tray_corners}: {'right' if right else 'WRONG'}")
    print(f"\n{'part':<18}{'tier':<6}{'sides':<24}{'tightest inside corner':<30}sharp wire holes")
    bad = [] if right else ["the check itself is wrong"]
    for r in rows:
        tier, radius, deep = r["corner"]
        print(f"{r['name']:<18}{r['tier']:<6}{str(len(r['sides'])) + ': ' + ' '.join(r['sides']):<24}"
              f"{('R' + str(radius) + ', ' + str(deep) + ' deep: ' + tier) if radius else 'none':<30}"
              f"{('Ø' + str(r['sharp'][0]) + ' at ' + str(len(r['sharp'])) + ' mouths') if r['sharp'] else '-'}")
        if r["tier"] == "D":
            why = [f"{len(r['sides'])} sides"] * (len(r["sides"]) > 3) + ["inside corner too tight"] * (tier == "D")
            why += [f"{r['unreached']} faces no cutter or drill reaches"] * bool(r["unreached"])
            why += [f"square inside corners no cutter leaves, at {r['square']}"] * bool(r["square"])
            bad.append(f"{r['name']}: tier D ({', '.join(why)})")
        if len(r["sides"]) > 2 and r["name"] not in REASONS:
            bad.append(f"{r['name']}: cut from {len(r['sides'])} sides without a written reason")
        if r["open pins"]:
            bad.append(f"{r['name']}: a pin's hole with less than {SLIT} mm of metal round it, how wide and where: {r['open pins']}")
        if r["sharp"]:
            bad.append(f"{r['name']}: sharp edge where wires pass")
        if len(r["needed"]) > len(r["sides"]):
            bad.append(f"{r['name']}: needs {len(r['needed'])} sides, SETUPS has {len(r['sides'])}")
    for r in all_:
        places, why = MEANT_THIN.get(r["name"], (0, ""))
        if len(r["thin"]) > places:
            bad.append(f"{r['name']}: metal thinner than {THIN} mm between two cuts, thickness and place: {r['thin']}" + (f". {places} of them is meant: {why}" if places else ""))
        elif len(r["thin"]) < places:
            bad.append(f"{r['name']}: MEANT_THIN has {places} thin places, only {len(r['thin'])} are there")
    bad += [f"{n}: the cutters leave {what}" for n, found in left.items() for what in found]
    bad += mill.left_out("judged for machining", SETUPS)
    print(f"\nTimes a part is clamped, all milled parts together: {sum(len(r['sides']) for r in rows)}")
    for r in rows:
        if r["name"] in REASONS:
            print(f"  {r['name']}, {len(r['sides'])} sides. {REASONS[r['name']]}" + (f". Four allowed: {FOUR_SIDES[r['name']]}" if len(r["sides"]) > 3 else ""))
    print(f"\nThinner than {THIN} mm, and meant so: " + "; ".join(f"{n}, {k} place{'s' * (k > 1)}: {why}" for n, (k, why) in MEANT_THIN.items()))
    for b in bad:
        print("FAIL ", b)
    print("Verdict:", f"FAIL, {len(bad)} faults" if bad else "pass")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
