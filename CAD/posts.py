"""Does a round post turn along with its screw? What turns the base's four posts, the tool holders' and the touch probe's, and what holds them then.

Run:  python CAD/posts.py          (half a minute)

A screw in a post's end pulls and also turns it. While it is tightened, part of its torque goes through the thread into the post, and only the friction under the
post's end holds against that; before the screw bites, nothing does. Undoing it asks for more: cured thread glue has to break first, and all of that goes into the post.

  the base's posts    stand with a flat end in a groove across each corner of the top plate, which holds them, tightening or undoing, at either end. The plate's
                      corner is bent on the drawn part, by finite elements: the post is rigid and lies in its groove with all its play to one side, touching pushes
                      but does not pull, and there is no friction
  the others          have two flats for a spanner. No groove: their plate ends 10 mm from the post's middle, and its edge would give. The bench holders' are bought,
                      of steel, with shorter threads and flats; the touch probe's are of aluminium

The glue's torque is the maker's for a nut (GLUE), taken along to our screws by the area of glued thread and how far out it lies: the highest of its three figures,
and glue on the whole of the thread, although arm/order.toml asks for it on the screw's end only. It is for steel. The maker gives nothing for aluminium.
"""

from __future__ import annotations

import math
import sys

import numpy as np
import scipy.sparse as sp

import dims as D
import fea
import fit
from screws import HOLDERS, SCREWS, tight

# N·m that break loose a nut which nobody had tightened, the thread's middle diameter and the nut's height, mm: Henkel's sheet for Loctite 243, November 2020,
# black bolts and steel nuts after 72 hours. https://assets.testequity.com/te1/Documents/pdf/loctite/Loctite_1329505_243_Technical-Datasheet_0125.pdf
GLUE = {"M6": (3.0, 5.35, 5.2), "M10": (26.0, 9.03, 8.4), "M16": (44.0, 14.70, 14.8)}
M8_MIDDLE, M8_PITCH = 7.19, 1.25
SLIPS = (0.10, 0.20)        # friction between metals, from a little oil to dry: the thread's, and that under a post's end
DENTS = 5.0                 # mm³ of metal that may be over its yield where the post's edge presses: a dent of a tenth of a millimetre, which holds nothing up
JAWS = 8.0, fit.SPANNER[0]  # mm, the thinnest and the thickest jaws the parts list asks for, of the adjustable spanner
STEEL = 235.0               # MPa, the least that plain steel yields at


def undone(deep):
    """N·m that a post feels at most as an M8, glued over this length, breaks loose."""
    holds = max(2 * torque * 1000 / (math.pi * middle ** 2 * high) for torque, middle, high in GLUE.values())      # MPa, on the thread's middle cylinder
    return holds * math.pi * M8_MIDDLE ** 2 / 2 * deep / 1000


def tightened():
    """The least and the most N·m that go into a post as its M8 is drawn tight, and the screw's pull, N."""
    pull = tight("top plate to posts") / (.2 * 8 / 1000)
    return *(pull * (M8_PITCH / (2 * math.pi) + f * M8_MIDDLE / 2 / math.cos(math.radians(30))) / 1000 for f in SLIPS), pull


def corner(torque):
    """MPa in the top plate's corner that all but DENTS mm³ of its metal stay under, as a post in its groove is turned by this torque, N·m. The same for either way round, as
    the groove lies across the corner."""
    import gmsh
    from pypardiso import PyPardisoSolver
    at, (wide, deep) = D.POST_AT * math.sqrt(2), D.POST_GROOVE
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.option.setString("Geometry.OCCTargetUnit", "MM")
    plate = gmsh.model.occ.importShapes(str(fea.HERE / "base/base-top.step"))
    gmsh.model.occ.rotate(plate, 0, 0, 0, 0, 0, 1, math.pi / 4)             # now the groove runs along x, and the corner points along y
    gmsh.model.occ.synchronize()
    under = gmsh.model.getBoundingBox(3, 1)[2]
    near, reach = gmsh.model.mesh.field.add("Box"), D.POST_D / 2 + 4
    for key, value in dict(VIn=.8, VOut=6., XMin=-reach, XMax=reach, YMin=at - reach, YMax=at + reach, ZMin=under - 1, ZMax=under + deep + 1.5, Thickness=8.).items():
        gmsh.model.mesh.field.setNumber(near, key, value)
    gmsh.model.mesh.field.setAsBackgroundMesh(near)
    x, tets = fea.mesh(None, 6., 12)
    half = math.sqrt((D.POST_D / 2) ** 2 - (D.POST_FLATS[0] / 2) ** 2)      # half as wide as a flat is
    beside = (np.abs(x[:, 0]) <= half) & (x[:, 2] >= under - .01) & (x[:, 2] <= under + deep - .3)
    touch = [np.where(beside & (np.abs(x[:, 1] - at - side * wide / 2) < .02))[0] for side in (1, -1)]
    if min(map(len, touch)) < 20:
        raise RuntimeError(f"the groove's walls are not where dims.POST_GROOVE has them ({[len(t) for t in touch]} nodes)")
    nodes, way = np.concatenate(touch), np.repeat([1.0, -1.0], [len(t) for t in touch])
    b, vol = fea.b_matrices(x, tets)
    d = fea.elasticity()
    ke = np.einsum("egji,jk,egkl,eg->eil", b, d, b, vol, optimize=True)
    dof = (3 * tets[:, :, None] + np.arange(3)).reshape(len(tets), 30)
    k = sp.csr_matrix((ke.ravel(), (np.repeat(dof, 30, 1).ravel(), np.tile(dof, (1, 30)).ravel())), shape=(3 * len(x),) * 2)
    free = np.where(np.repeat(x[:, 1] >= 10, 3))[0]                         # held along its middle, 40 mm away
    place = np.full(3 * len(x), -1)
    place[free] = np.arange(len(free))
    kr, push = k[free][:, free], np.zeros((len(free), len(nodes)))
    push[place[3 * nodes + 1], np.arange(len(nodes))] = way
    solver = PyPardisoSolver(mtype=2)
    moves = solver.solve(sp.triu((kr + kr.T) * .5, format="csr"), push)
    solver.free_memory(everything=True)
    gives = (moves[place[3 * nodes + 1]].T * way).T                         # how far each node of the walls yields to a push of 1 N on each other one
    turns, on = np.column_stack([way, way * x[nodes, 0]]), np.ones(len(nodes), bool)        # the post's own two: a shift, a turn
    for _ in fea.looked.until("the post lies in its groove", 200):
        a = np.where(on)[0]
        m = np.zeros((len(a) + 2,) * 2)
        m[:-2, :-2], m[:-2, -2:], m[-2:, :-2] = gives[np.ix_(a, a)], -turns[a], turns[a].T
        found = np.linalg.solve(m, np.append(np.zeros(len(a) + 1), torque * 1000))
        force = np.zeros(len(nodes))
        force[a] = found[:-2]
        now = np.where(on, force > 0, gives @ force - turns @ found[-2:] < -1e-9)       # what would pull lets go, what the post would cut into touches
        if (now == on).all():
            break
        on = now
    u = np.zeros(3 * len(x))
    u[free] = moves @ force
    s = np.einsum("jk,egkl,el->egj", d, b, u[dof])
    vm = np.sqrt(.5 * ((s[..., 0] - s[..., 1]) ** 2 + (s[..., 1] - s[..., 2]) ** 2 + (s[..., 2] - s[..., 0]) ** 2) + 3 * (s[..., 3:] ** 2).sum(-1)).ravel()
    order = np.argsort(-vm)
    return float(vm[order][np.searchsorted(np.cumsum(vol.ravel()[order]), DENTS)])


def spanner(post_d, across, torque):
    """MPa under the jaws: they press at the ends of the two flats, each on a third of its length."""
    wide = math.sqrt(post_d ** 2 - across ** 2)
    return torque * 1000 / (wide * 2 / 3) / (wide / 3 * JAWS[0])


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    least, most, pull = tightened()
    long = {g[0]: g[2] for g in SCREWS} | {n: h[0] for n, h in HOLDERS.items()}
    below = D.BASE_PLATE[2] - D.POST_HEAD_SINK
    base = {"below": long["posts to base plate"] - below, "on top": long["top plate to posts"] - (D.BASE_SEAT + D.TOP_POCKET - D.POST_GROOVE[1])}
    plate = D.HOLDER_FLOOR + D.HOLDER_TAPE + D.HOLDER_WALL
    held = long["tools' holders, plate and foot to the posts"]
    bought = {"below": held - (D.HOLDER_FOOT[4] - D.POST_HEAD_SINK), "on top": held - plate}
    probe = {"below": long["probe's posts to base plate"] - below, "on top": long["touch probe's holder, plate to its posts"] - plate}
    print(f"An M8 drawn to {tight('top plate to posts'):g} N·m pulls with {pull / 1000:.1f} kN and turns its post with {least:.1f} to {most:.1f} N·m")
    for what, d in (("base post", D.POST_D), ("holder post, probe post", D.HOLDER_POST)):
        by = [2 / 3 * pull * f * ((d / 2) ** 3 - 4.5 ** 3) / ((d / 2) ** 2 - 4.5 ** 2) / 1000 for f in SLIPS]
        print(f"  {what}, Ø{d:g}: the friction under its end holds {by[0]:.1f} to {by[1]:.1f} N·m, and nothing before the screw bites")
    print("Undone, glued along the whole of its thread:", "; ".join(f"{what} {', '.join(f'{end} {mm:g} mm in, {undone(mm):.0f} N·m' for end, mm in ends.items())}" for what, ends in (("base post", base), ("bench holder's post", bought), ("touch probe's post", probe))))
    worst, rows = undone(max(base.values())), []
    rows.append((f"the top plate's corner, a post turned in its groove by {worst:.0f} N·m", corner(worst), fea.YIELD))
    rows.append((f"a base post's flats under a spanner of {D.POST_FLATS[0]:g}, the same", spanner(D.POST_D, D.POST_FLATS[0], worst), fea.YIELD))
    for what, ends, (across, *_), yields in (("bench holder's", bought, D.HOLDER_POST_FLATS, STEEL), ("touch probe's", probe, D.PROBE_POST_FLATS, fea.YIELD)):
        slim = undone(max(ends.values()))
        rows.append((f"a {what} post's flats under a spanner of {across:g}, {slim:.0f} N·m", spanner(D.HOLDER_POST, across, slim), yields))
    bad = []
    for what, stress, yields in rows:
        print(f"  {what:<78} {stress:5.0f} of {yields:.0f} MPa  x{yields / stress:.2f}")
        bad += [what] if stress > yields else []
    for what, free, jaws in (("a base post under the top plate", D.POST_FLATS[1] - D.POST_GROOVE[1], JAWS[1]), ("a bench holder's post", D.HOLDER_POST_FLATS[2], fit.OPEN_17[0]), ("a touch probe's post", D.PROBE_POST_FLATS[2], JAWS[1])):
        if free < jaws + 1:
            bad.append(f"{what}: its flats are free over {free:g} mm, its spanner is up to {jaws:g} thick")
    print("Verdict:", f"FAIL: {'; '.join(bad)}" if bad else "pass, every post is held at both its screws, whichever way they turn")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
