"""The shape of the layers: a number for every place in and round the part, its "level". A layer is where the level has one value.

In a flat print the level is the height. Here it is bent, so that the layers
  - run along gentle tops, which then come out without steps,
  - lean under an overhang, so that each line still lies on the one below,
  - stay flat on the plate, lean no more than the toolhead has room for, and stay between the thinnest and the thickest line.

How: along a gentle top the level is asked not to change at all, so that the top is one layer. An overhang pulls on the direction in
which its neighbourhood is built, blended over `smooth` millimetres. The level that fits all this best is a least-squares sum over the
grid. What it breaks (lean, thickness, overhang) is put right and the sum done again, a few times. This follows S3-Slicer (Zhang and others, 2022), but works on the level itself and
not on a deformed copy of the part, as Neural Slicer (Liu and others, 2024) shows that a copy loses the overhang limit on the way back.

The level always grows upwards, so a layer has one height over each x and y. That keeps ordering simple: whatever is
printed lies under the layer that is being printed. The price: no part is built sideways or from below.
"""

from __future__ import annotations

import math
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass

import numpy as np
from scipy import ndimage, sparse
from scipy.sparse.linalg import LinearOperator, cg

MOST_NODES = 250_000
AIR = 0.03              # how much the air round the part counts against the part itself
TURNS = (8, 3)          # on a grid twice as coarse, then on the real one
FIRM = 30.0             # how much a surface that wants something counts against the plain material round it


@dataclass
class Field:
    low: np.ndarray         # the grid's first node
    step: float
    level: np.ndarray       # nx x ny x nz
    lean: np.ndarray        # the most lean allowed at each node, degrees

    def at(self, points):
        return ndimage.map_coordinates(self.level, ((points - self.low) / self.step).T, order=1, mode="nearest")

    def way(self, points):
        """The level's steepest way at each point (not of length 1: a long one means thin layers)."""
        c = ((points - self.low) / self.step).T
        return np.column_stack([ndimage.map_coordinates(g, c, order=1, mode="nearest") for g in np.gradient(self.level, self.step)])

    def heights(self, level):
        """The height of one layer over every x and y of the grid."""
        up = self.level >= level
        k = np.clip(up.argmax(2), 1, None)
        k[~up.any(2)] = self.level.shape[2] - 1
        i, j = np.indices(k.shape)
        a, b = self.level[i, j, k - 1], self.level[i, j, k]
        return self.low[2] + self.step * (k - 1 + (level - a) / (b - a))


def _unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def leaned(d, most):
    """Directions leaning no more than `most` degrees off upright."""
    d = _unit(d)
    flat = np.linalg.norm(d[..., :2], axis=-1)
    lean = np.arctan2(flat, d[..., 2])
    use = np.minimum(lean, np.radians(most))
    out = np.empty_like(d)
    out[..., :2] = d[..., :2] * (np.sin(use) / np.maximum(flat, 1e-12))[..., None]
    out[..., 2] = np.cos(use)
    return out


def _wishes(normal, d, z, set_):
    """What each piece of the part's surface wants its layers to face: (which pieces, the direction)."""
    down = -normal[:, 2]
    ceiling = (down >= math.sin(math.radians(set_["bridge"]))) & (z > 0.05)
    hang = -(normal * d).sum(1)
    limit = math.sin(math.radians(set_["overhang"] - 2.0))                  # two degrees in hand, as the blend gives some back
    over = (hang > limit) & ~ceiling & (z > 0.05)
    want = np.zeros_like(normal)
    want[ceiling] = [0.0, 0.0, 1.0]
    # the smallest turn that brings the overhang inside: in the plane of d and the normal
    m = -normal[over]
    across = _unit(d[over] - (d[over] * m).sum(1)[:, None] * m)
    want[over] = limit * m + math.sqrt(1 - limit**2) * across
    pulls = ceiling | over
    return pulls, want


def _along(fine, rows, low, step, n):
    """The sum that asks the level not to change along these triangles, as a matrix over the grid's nodes."""
    a, b, c = np.moveaxis(fine.corners()[rows], 1, 0)
    normal, area = (v[rows] for v in fine.normals())
    one = _unit(b - a)
    ways = np.stack([one, np.cross(normal, one)], 1)                        # two directions in each triangle
    at = ((a + b + c) / 3 - low) / step
    cell = np.clip(np.floor(at).astype(int), 0, np.array(n) - 2)
    u = at - cell
    cols, values = [], []
    for corner in np.ndindex(2, 2, 2):
        part = [np.where(corner[k], u[:, k], 1 - u[:, k]) for k in range(3)]
        slope = np.stack([(1 if corner[k] else -1) * part[(k + 1) % 3] * part[(k + 2) % 3] for k in range(3)], 1)
        values.append(np.einsum("ijk,ik->ij", ways, slope))
        cols.append(np.ravel_multi_index((cell + corner).T, n))
    values = np.stack(values, 2) * np.sqrt(FIRM * area / step**2)[:, None, None]
    cols = np.repeat(np.stack(cols, 1)[:, None, :], 2, axis=1)
    lines = np.broadcast_to(np.arange(values.shape[0] * 2).reshape(-1, 2, 1), values.shape)
    m = sparse.csr_matrix((values.ravel(), (lines.ravel(), cols.ravel())), (values.shape[0] * 2, int(np.prod(n))))
    return (m.T @ m).tocsr()


def _solve(diagonal, pairs, weight, right, start, tight=1e-5, more=None):
    """x where  diagonal*x + sum over pairs of weight*(x_a - x_b) + more*x  =  right."""
    n = len(diagonal)
    a, b = pairs
    m = sparse.coo_matrix((np.concatenate([-weight, -weight]), (np.concatenate([a, b]), np.concatenate([b, a]))), (n, n)).tocsr()
    d = diagonal + np.bincount(a, weight, n) + np.bincount(b, weight, n)
    m = m + sparse.diags(d)
    if more is not None:
        m = m + more
        d = m.diagonal()
    x, bad = cg(m, right, x0=start, rtol=tight, maxiter=3000, M=LinearOperator((n, n), matvec=lambda v: v / d))
    if bad:
        raise RuntimeError("the layers' shape did not settle")
    return x


def _settle(fine, inside, low, step, set_, line, most_lean, held, start, turns):
    """The field on one grid. fine = the part's triangles, none longer than a cell; inside = which nodes lie in it (nx x ny x nz)."""
    n = inside.shape
    number = np.arange(inside.size).reshape(n)
    z = low[2] + step * np.arange(n[2])
    weight_at = ndimage.maximum_filter(inside, 3).astype(float) * (1 - AIR) + AIR
    pairs = [(number[:-1].ravel(), number[1:].ravel()), (number[:, :-1].ravel(), number[:, 1:].ravel()), (number[:, :, :-1].ravel(), number[:, :, 1:].ravel())]
    w = [np.minimum(weight_at.ravel()[a], weight_at.ravel()[b]) for a, b in pairs]
    both, both_w = tuple(np.concatenate([p[i] for p in pairs]) for i in (0, 1)), np.concatenate(w)

    limit = np.broadcast_to(np.asarray(most_lean(np.maximum(z, 0.0)), float), n).copy()
    limit[:, :, z <= set_["flat"]] = 0.0
    if held is not None:
        limit *= held(np.moveaxis(np.indices(n), 0, -1).reshape(-1, 3) * step + low).reshape(n)
    normal, area = fine.normals()
    middle = fine.corners().mean(1)
    node = np.clip(np.round((middle - low) / step).astype(int), 0, np.array(n) - 1)
    node = np.ravel_multi_index(node.T, n)
    steep = np.degrees(np.arccos(np.clip(normal[:, 2], -1, 1)))
    tops = (steep <= set_["follow"]) & (steep <= limit.ravel()[node] + 0.5) & (middle[:, 2] > set_["flat"])
    along = _along(fine, tops, low, step, n)
    known = np.broadcast_to(z <= set_["flat"] + 1e-9, n).ravel()
    free = np.nonzero(~known)[0]
    place = -np.ones(inside.size, int)
    place[free] = np.arange(len(free))

    along_free, along_known = along[free][:, free], along[free][:, known] @ np.broadcast_to(z, n).ravel()[known]
    level = np.broadcast_to(z, n).astype(float).copy() if start is None else start.at(np.moveaxis(np.indices(n), 0, -1).reshape(-1, 3) * step + low).reshape(n)
    level[:, :, z <= set_["flat"] + 1e-9] = z[z <= set_["flat"] + 1e-9]
    d = np.zeros((inside.size, 3))
    d[:, 2] = 1.0
    ease, stiff = np.ones(inside.size), np.ones(inside.size)
    pull = 1.0 / (set_["smooth"] / step) ** 2
    thin, thick = line["height"] / (line["thickest"] * 0.97), line["height"] / (line["thinnest"] * 1.03)
    for _ in range(turns):
        field = Field(low, step, level, limit)
        here = _unit(field.way(middle))
        wants, want = _wishes(normal, here, middle[:, 2], set_)
        want = leaned(want[wants], (limit.ravel() * ease)[node[wants]])
        strong = FIRM * area[wants] / step**2
        load = np.bincount(node[wants], strong, inside.size)
        right = np.column_stack([np.bincount(node[wants], strong * want[:, k], inside.size) for k in range(3)]).astype(float)
        right[:, 2] += pull * 0.15                                          # where nothing pulls, the layers settle back to flat
        with ThreadPoolExecutor(3) as three:
            d = np.column_stack(list(three.map(lambda k: _solve(load + pull * 0.15, both, both_w, right[:, k], d[:, k], 1e-3), range(3))))
        d = leaned(d, limit.ravel() * ease)
        # the level whose steps fit these directions, each as long as the thickness allows
        long = np.clip(np.linalg.norm(np.stack(np.gradient(level, step), -1), axis=-1).ravel(), thin, thick)
        goal = d * long[:, None]
        total, diagonal = np.zeros(inside.size), np.zeros(inside.size)
        firm = 1 + ndimage.maximum_filter(np.minimum(load, FIRM).reshape(n), 2).ravel() + stiff - 1
        fit = [wk * np.minimum(firm[a], firm[b]) for (a, b), wk in zip(pairs, w)]
        fit_w = np.concatenate(fit)
        for k, ((a, b), wk) in enumerate(zip(pairs, fit)):
            rise = wk * step * (goal[a, k] + goal[b, k]) / 2
            total += np.bincount(b, rise, inside.size) - np.bincount(a, rise, inside.size)
        a, b = both
        for one, other in ((a, b), (b, a)):                                 # nodes whose level is known already
            edge = known[other] & ~known[one]
            total += np.bincount(one[edge], fit_w[edge] * level.ravel()[other[edge]], inside.size)
            diagonal += np.bincount(one[edge], fit_w[edge], inside.size)
        kept = ~known[a] & ~known[b]
        flat_level = level.ravel().copy()
        flat_level[free] = _solve(diagonal[free], (place[a[kept]], place[b[kept]]), fit_w[kept], total[free] - along_known, flat_level[free], 1e-6, along_free)
        level = flat_level.reshape(n)
        # where the level leans more than it was asked to, ask for less
        g = np.stack(np.gradient(level, step), -1)
        lean = np.degrees(np.arctan2(np.linalg.norm(g[..., :2], axis=-1), g[..., 2])).ravel()
        long = np.linalg.norm(g, axis=-1).ravel()                           # where a line gets too thick or too thin, insist
        stiff = np.where(inside.ravel() & ((long < thin) | (long > thick)), np.minimum(stiff * 2, 30.0), stiff)
        ease = np.clip(ease * np.where(lean > limit.ravel(), limit.ravel() / np.maximum(lean, 1e-6), 1.02), 0.2, 1.0)
    return Field(low, step, level, limit)


def prepared(part, set_):
    """The part on both grids, which does not change when the layers are shaped again: what shape() takes."""
    from part import finer
    low, step, n = grid(part, set_)
    out = []
    for s in (2 * step, step):
        nodes = n if s == step else tuple(int(v) for v in np.ceil((np.array(n) - 1) / 2).astype(int) + 1)
        fine = finer(part, s)
        out.append((fine, inside(fine, low, s, nodes), low, s))
    return out


def shape(grids, set_, line, most_lean, held=None):
    """The field for a prepared part. most_lean(heights) = the lean the toolhead has room for there, degrees;
    held(points) = how much of that is left, 0 to 1, where a place was found blocked."""
    field = None
    for (fine, filled, low, step), turns in zip(grids, TURNS):
        field = _settle(fine, filled, low, step, set_, line, most_lean, held, field, turns)
    if (np.diff(field.level, axis=2) <= 0.05 * field.step).any():
        raise RuntimeError("the layers fold over: use a larger layers.smooth or a smaller layers.lean")
    return field


def grid(part, set_):
    """The grid round a part: (its first node, the step, the number of nodes)."""
    step = set_["grid"]
    while True:
        low = np.array([part.points[:, 0].min() - 3 * step, part.points[:, 1].min() - 3 * step, 0.0])
        n = np.ceil((part.points.max(0) + [3 * step, 3 * step, 6 * step] - low) / step).astype(int) + 1
        if n.prod() <= MOST_NODES:
            return low, step, tuple(int(v) for v in n)
        step *= 1.1


def report(field, part, set_, line):
    """What the bending is worth, against flat layers: overhangs, steps on top, and the lean and thickness it takes."""
    normal, area = part.normals()
    middle = part.corners().mean(1)
    g = field.way(middle)
    out = {}
    up = np.tile([0.0, 0.0, 1.0], (len(normal), 1))
    off_plate = middle[:, 2] > 0.05
    for name, d in (("flat", up), ("curved", _unit(g))):
        hang = -(normal * d).sum(1)
        ceiling = -normal[:, 2] >= math.sin(math.radians(set_["bridge"]))
        slope = np.degrees(np.arccos(np.clip((normal * d).sum(1), -1, 1)))
        out[name] = {
            "overhang_mm2": float(area[(hang > math.sin(math.radians(set_["overhang"]))) & ~ceiling & off_plate].sum()),
            "steps_on_tops_mm": float((area * np.sin(np.radians(slope)) / line["height"])[normal[:, 2] >= math.cos(math.radians(set_["follow"]))].sum()),
        }
    lean = np.degrees(np.arctan2(np.linalg.norm(g[:, :2], axis=1), g[:, 2]))
    out["lean_deg"] = float(lean.max())
    out["thickness_mm"] = [float(v) for v in np.percentile(line["height"] / np.linalg.norm(g, axis=1), [0.1, 99.9])]
    return out


def inside(fine, low, step, n):
    """Which nodes of the grid lie in the part, by counting the skins above each of them. Triangles must be no longer than a cell."""
    a, b, c = np.moveaxis((fine.corners() - low) / step + [1.37e-4, 2.71e-4, 0.0], 1, 0)      # a hair aside, so that no node lies on an edge
    turn = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
    first = np.ceil(np.minimum(np.minimum(a, b), c)[:, :2]).astype(int)
    count = np.zeros(n)
    for i in (0, 1):
        for j in (0, 1):
            x, y = first[:, 0] + i, first[:, 1] + j
            with np.errstate(divide="ignore", invalid="ignore"):
                u = ((x - a[:, 0]) * (c[:, 1] - a[:, 1]) - (y - a[:, 1]) * (c[:, 0] - a[:, 0])) / turn
                v = ((b[:, 0] - a[:, 0]) * (y - a[:, 1]) - (b[:, 1] - a[:, 1]) * (x - a[:, 0])) / turn
                hit = (turn != 0) & (u >= 0) & (v >= 0) & (u + v <= 1)
            z = a[hit, 2] + u[hit] * (b[hit, 2] - a[hit, 2]) + v[hit] * (c[hit, 2] - a[hit, 2])
            np.add.at(count, (x[hit], y[hit], np.clip(np.floor(z).astype(int), 0, n[2] - 1)), np.sign(turn[hit]))
    return np.cumsum(count[:, :, ::-1], axis=2)[:, :, ::-1] > 0.5
