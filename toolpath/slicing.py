"""One layer after another turned into lines of plastic: walls, closed skins, infill.

A layer is a bent sheet with one height over each x and y, so all of this is done flat, on the sheet seen from above, and
lifted back afterwards. The amount of plastic stays exact: a strip `width` wide as seen from above, times the upright distance to the
layer below, is the volume between the two sheets, however they lean.
"""

from __future__ import annotations

import math

import numpy as np
import shapely
from shapely import affinity
from shapely.geometry import LineString, MultiLineString, MultiPolygon, Polygon

KINDS = ("travel", "outer wall", "inner wall", "skin", "infill")
SPACING = 0.8           # most distance between two points of a line, mm
SPECK = 0.05            # areas smaller than this are left out, mm2


def contours(faces, points, level_at, level):
    """The closed loops where a layer cuts the part's skin, seen from above; the part lies on their left."""
    t = level_at[faces]
    above = t > level
    count = above.sum(1)
    rows = np.nonzero((count == 1) | (count == 2))[0]
    if not len(rows):
        return []
    alone = np.where(count[rows] == 1, above[rows].argmax(1), (~above[rows]).argmax(1))         # the corner on its own side
    f = faces[rows]
    a, b, c = (f[np.arange(len(f)), (alone + i) % 3] for i in range(3))
    ends = np.stack([np.sort(np.column_stack([a, b]), 1), np.sort(np.column_stack([c, a]), 1)], 1)
    swap = count[rows] == 2
    ends[swap] = ends[swap][:, ::-1]
    edges, ids = np.unique(ends.reshape(-1, 2), axis=0, return_inverse=True)
    ids = ids.reshape(-1, 2)
    la, lb = level_at[edges[:, 0]], level_at[edges[:, 1]]
    w = ((level - la) / (lb - la))[:, None]
    at = points[edges[:, 0], :2] * (1 - w) + points[edges[:, 1], :2] * w
    onward = {}
    for i, j in ids.tolist():
        onward.setdefault(i, []).append(j)
    loops = []
    while onward:
        first = next(iter(onward))
        loop, here = [first], first
        while here in onward:
            ways = onward[here]
            after = ways.pop()
            if not ways:
                del onward[here]
            here = after
            if here == first:
                break
            loop.append(here)
        if here == first and len(loop) > 2:
            loops.append(at[loop])
    return loops


def _polygons(shape):
    if shape.is_empty:
        return []
    if isinstance(shape, Polygon):
        return [shape]
    return [g for g in getattr(shape, "geoms", []) if isinstance(g, Polygon)]


def region(loops):
    """The area inside the loops: those turning left are filled, those turning right are holes."""
    shapes = []
    for loop in loops:
        x, y = loop[:, 0], loop[:, 1]
        area = (x * np.roll(y, -1) - np.roll(x, -1) * y).sum() / 2
        if abs(area) > SPECK / 5:
            shapes.append((abs(area), area > 0, Polygon(loop).buffer(0)))
    out = MultiPolygon()
    for _, solid, p in sorted(shapes, key=lambda v: -v[0]):
        out = out.union(p) if solid else out.difference(p)
    return MultiPolygon([p for p in _polygons(out.simplify(0.01)) if p.area > SPECK])


def _hatch(area, spacing, angle):
    """Parallel lines over an area, joined end to end where the way from one to the next stays inside it."""
    if area.is_empty:
        return []
    turned = affinity.rotate(area, -angle, origin=(0, 0))
    x0, y0, x1, y1 = turned.bounds
    rows = np.arange(math.ceil(y0 / spacing), math.floor(y1 / spacing) + 1) * spacing
    if not len(rows):
        return []
    cut = shapely.intersection(turned, MultiLineString([[(x0 - 1, y), (x1 + 1, y)] for y in rows]))
    pieces = [np.array(g.coords) for g in getattr(cut, "geoms", [cut]) if isinstance(g, LineString) and g.length > 0.2]
    if not pieces:
        return []
    ends = np.array([[p[0], p[-1]] for p in pieces])
    left = np.ones(len(pieces), bool)
    room = turned.buffer(0.05)
    shapely.prepare(room)
    order = np.lexsort((ends[:, 0, 0], ends[:, 0, 1]))
    lines = []
    for start in order:
        if not left[start]:
            continue
        left[start] = False
        line = [ends[start, 0], ends[start, 1]]
        while True:
            gap = np.linalg.norm(ends - line[-1], axis=2)
            gap[~left] = np.inf
            i, side = np.unravel_index(gap.argmin(), gap.shape)
            if not gap[i, side] < 2.2 * spacing or not room.covers(LineString([line[-1], ends[i, side]])):
                break
            left[i] = False
            line += [ends[i, side], ends[i, 1 - side]]
        lines.append(np.array(line))
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    return [p @ np.array([[c, s], [-s, c]]) for p in lines]


def _owned(ring, i, area, w, last):
    """A wall line with the width it has to fill at each point: its own strip, less where the walls of the other side come close,
    more where the gap between them is too narrow for a line of its own."""
    ring = spaced(ring)
    way = _unit(np.roll(ring[:-1], -1, 0) - np.roll(ring[:-1], 1, 0))
    depth = (i + 1.5) * w                                                   # where the next line would run
    probe = shapely.points(ring[:-1] + w * np.column_stack([-way[:, 1], way[:, 0]]))
    far = shapely.distance(probe, area.boundary) * np.where(shapely.contains(area, probe), 1, -1)
    half = (depth + far) / 2                                                # half of the wall's thickness here
    most = 1.4 * w if last else 1.5 * w
    width = np.where(half < depth - 0.02 * w, half - i * w, w)
    width = np.where(width > most, w, np.clip(width, 0.0, most))
    return np.column_stack([ring, np.append(width, width[0])])


def _unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=1), 1e-12)[:, None]


def fill(regions, k, line):
    """The lines of layer k, island by island: [(kind, points seen from above and the line's width)], and the area too thin for a line, mm2."""
    w, here = line["width"], regions[k]
    if here.is_empty:
        return [], 0.0
    core = here.buffer(-line["walls"] * w)
    covered = core
    for step in range(1, line["skins"] + 1):
        for other in (k + step, k - step):
            if other < 0:
                continue                                                    # the plate closes the bottom, and the layers next to it are skins below
            covered = covered.intersection(regions[other]) if other < len(regions) else MultiPolygon()
    if k < line["skins"]:
        covered = MultiPolygon()
    skin = core.difference(covered).buffer(-0.1).buffer(0.1 + w).intersection(core)
    sparse = core.difference(skin)
    small = [p for p in _polygons(sparse) if p.area < 8 * w / max(line["infill"], 0.01)]
    skin = shapely.union_all([skin, *small])
    sparse = core.difference(skin)
    angle = line["infill_angle"] + 90.0 * (k % 2)
    out = []
    islands = _polygons(here)
    for island in islands:
        lines = []
        for i in reversed(range(line["walls"])):
            for p in _polygons(island.buffer(-(i + 0.5) * w)):
                for ring in (shapely.geometry.polygon.orient(p).exterior, *shapely.geometry.polygon.orient(p).interiors):    # the part on the left
                    if ring.length > 4 * w:
                        lines.append((1 if i == 0 else 2, _owned(np.array(ring.simplify(0.01).coords), i, island, w, i == line["walls"] - 1)))
        inner = island.buffer(0.01)
        for kind, area, spacing in ((3, skin, w), (4, sparse, w / max(line["infill"], 1e-3))):
            if kind == 4 and line["infill"] <= 0:
                continue
            for p in _polygons(area.intersection(inner)):
                lines += [(kind, np.column_stack([q, np.full(len(q), w)])) for q in _hatch(p.buffer(-0.4 * w), spacing, angle)] if p.area > SPECK else []
        out.append(lines)
    lost = here.difference(here.buffer(-w / 2).buffer(w / 2 + 0.05))
    return out, float(lost.buffer(-0.05).buffer(0.05).area)


def ordered(islands, here):
    """The islands' lines in the order they are printed, each begun where the way to it is short; closed lines begin at a corner if they have one."""
    out, left = [], [list(lines) for lines in islands if lines]
    while left:
        i = min(range(len(left)), key=lambda j: min(np.linalg.norm(left[j][0][1][:, :2] - here, axis=1)))
        lines = left.pop(i)
        while lines:
            kinds = [k for k, _ in lines]
            if kinds[0] in (1, 2):
                kind, q = lines.pop(0)
                ring = q[:-1]
                flat = ring[:, :2]
                before, after = flat - np.roll(flat, 1, 0), np.roll(flat, -1, 0) - flat
                turn = np.degrees(np.abs(np.arctan2(before[:, 0] * after[:, 1] - before[:, 1] * after[:, 0], (before * after).sum(1))))
                cost = np.linalg.norm(flat - here, axis=1) - 5.0 * (turn > 30.0)
                q = np.roll(ring, -int(cost.argmin()), 0)
                q = np.concatenate([q, q[:1]])
            else:
                same = [j for j, k in enumerate(kinds) if k == kinds[0]]
                ways = [(np.linalg.norm(lines[j][1][e, :2] - here), j, e) for j in same for e in (0, -1)]
                _, j, e = min(ways)
                kind, q = lines.pop(j)
                q = q if e == 0 else q[::-1]
            out.append((kind, q))
            here = q[-1, :2]
    return out, here


def spaced(line, most=SPACING):
    """The same line with points no farther apart than this."""
    long = np.linalg.norm(np.diff(line[:, :2], axis=0), axis=1)
    keep = np.concatenate([[True], long > 1e-6])
    line, long = line[keep], long[long > 1e-6]
    n = np.maximum(np.ceil(long / most).astype(int), 1)
    at = np.concatenate([np.arange(m) / m + i for i, m in enumerate(n)] + [[len(n)]]) if len(n) else np.zeros(1)
    return np.column_stack([np.interp(at, np.arange(len(line)), line[:, c]) for c in range(line.shape[1])])


class Sheet:
    """One layer's top, and the one under it, to lift flat points onto."""

    def __init__(self, low, step, top, under):
        self.low, self.step, self.top, self.under = low, step, top, under
        self.slopes = np.gradient(top, step)

    def _at(self, grid, xy):
        c = np.clip((xy - self.low[:2]) / self.step, 0.0, np.array(grid.shape) - 1.001)
        i, j = c.astype(int).T
        u, v = (c - np.column_stack([i, j])).T
        return (1 - u) * ((1 - v) * grid[i, j] + v * grid[i, j + 1]) + u * ((1 - v) * grid[i + 1, j] + v * grid[i + 1, j + 1])

    def lift(self, xy):
        """(height, direction square to the sheet and upwards, upright distance to the sheet below)"""
        z = self._at(self.top, xy)
        up = np.column_stack([-self._at(self.slopes[0], xy), -self._at(self.slopes[1], xy), np.ones(len(xy))])
        return z, up / np.linalg.norm(up, axis=1)[:, None], z - self._at(self.under, xy)
