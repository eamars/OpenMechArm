"""The outer shape of a flat drawn part, as MuJoCo can touch it: cut from its STEP file height by height, and joined to few convex pieces.

    pieces("wrist/lock-ring")       the corners of each piece, mm, in the file's own frame. Kept in out/software until the file changes

CAD/meshes.py cuts the arm's parts coarsely, up to 3 mm beside them, which is right for a look at what is near. Where a tool is changed tenths of a millimetre count. These follow
the outline to OFF where it bulges and to HOLLOW in its hollow corners, where nothing reaches. Holes, pockets and the MIDDLE count as filled. The rims of the two outer faces are BROKEN
as the notes on the drawings ask, which the STEP files do not show: a tool plate with a sharp rim would catch where the recess's floor begins. sim/shapes_check.py holds them against the
drawn metal.
"""

from __future__ import annotations

import hashlib
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [p for p in (str(REPO / n) for n in ("sim/apps", "sim", "CAD", "arm", "Software")) if p not in sys.path]

import kept  # noqa: E402
import tool_change  # noqa: E402

OFF, HOLLOW = 0.03, 0.2         # mm
BROKEN = 0.2                    # mm: every edge is broken, 0.2 to 0.5 (docs/mechanics.md, the notes on the drawings)
MIDDLE = 26.0                   # mm round the axis: there the flange's hub, the contacts and the wires are, and no part of a holder


def _joined(area):
    """A level outline as convex pieces: triangles, joined as long as what comes out is convex but for a HOLLOW."""
    import shapely
    left = [g for g in shapely.get_parts(shapely.constrained_delaunay_triangles(area)) if g.area > 1e-6]
    k = 0
    while k < len(left):
        for i in range(len(left)):
            if i != k and shapely.length(shapely.intersection(left[i], left[k])) > 1e-6:
                hull = shapely.convex_hull(shapely.union(left[i], left[k]))
                if shapely.difference(hull, area).buffer(-HOLLOW / 2).is_empty:
                    left[k] = hull
                    del left[i]
                    k = -1
                    break
        k += 1
    return [shapely.get_coordinates(g)[:-1] for g in left]


def _cut(file):
    import meshes
    import shapely
    import solids
    lies = tool_change.FACE                             # the tool face looks up here, as the parts are flat that way
    shape = solids.placed(solids.pieces(solids.step(file))[0], np.linalg.inv(lies))
    heights = {}
    for piece in meshes.layers(shape):
        corners = np.array(piece)
        heights.setdefault((corners[0, 2], corners[-1, 2]), []).append(shapely.convex_hull(shapely.MultiPoint(corners[:, :2])))
    slabs = []
    for (low, high), flat in sorted(heights.items()):
        whole = shapely.union_all(flat).buffer(0.002, join_style="mitre").buffer(-0.002, join_style="mitre")
        filled = shapely.union_all([shapely.Polygon(g.exterior) for g in shapely.get_parts(shapely.union(whole, shapely.Point(0, 0).buffer(MIDDLE)))])
        if slabs and slabs[-1][1] == low and shapely.symmetric_difference(slabs[-1][2], filled).buffer(-OFF).is_empty:
            slabs[-1][1:] = high, shapely.union(slabs[-1][2], filled)       # it goes on as it was
        else:
            slabs.append([low, high, filled])
    out = []
    for low, high, area in slabs:
        for part in shapely.get_parts(area.simplify(OFF)):
            inside = part.buffer(-BROKEN)
            for flat in _joined(part):
                rim = shapely.get_coordinates(shapely.intersection(shapely.Polygon(flat), inside))
                ends = [(low, rim), (low + BROKEN, flat)] if low == slabs[0][0] and len(rim) else [(low, flat)]
                ends += [(high - BROKEN, flat), (high, rim)] if high == slabs[-1][1] and len(rim) else [(high, flat)]
                corners = np.array([[x, y, z, 1.0] for z, points in ends for x, y in points])
                out.append((corners @ lies.T)[:, :3].round(4).tolist())
    return out


@lru_cache
def pieces(step):
    file, store = REPO / "CAD" / f"{step}.step", REPO / "out" / "software" / f"outline-{step.replace('/', '-')}.json"
    mark = hashlib.md5(file.read_bytes() + Path(__file__).read_bytes() + (REPO / "CAD" / "meshes.py").read_bytes()).hexdigest()
    was = kept.read(store, {})
    if was.get("of") != mark:
        was = {"of": mark, "pieces": _cut(file)}
        store.parent.mkdir(parents=True, exist_ok=True)
        kept.write(store, was)
    return [np.array(p) for p in was["pieces"]]
