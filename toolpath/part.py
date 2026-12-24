"""A part from any STL or STEP file, standing on the plate: triangles whose corners are shared, z = 0 on the plate, x = y = 0 in its middle."""

from __future__ import annotations

import math
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [p for p in (str(REPO / "CAD"), str(REPO / "arm")) if p not in sys.path]


@dataclass
class Part:
    name: str
    points: np.ndarray      # n x 3
    faces: np.ndarray       # m x 3, turning left seen from outside
    open_edges: int         # edges that do not have a face on each side: the part has a hole in its skin there

    @property
    def size(self):
        return np.ptp(self.points, axis=0)

    def corners(self):
        return self.points[self.faces]

    def normals(self):
        """(outward unit normals, areas)"""
        a, b, c = np.moveaxis(self.corners(), 1, 0)
        n = np.cross(b - a, c - a)
        long = np.linalg.norm(n, axis=1)
        return n / np.maximum(long, 1e-15)[:, None], long / 2

    def volume(self):
        a, b, c = np.moveaxis(self.corners(), 1, 0)
        return float(np.einsum("ij,ij->i", a, np.cross(b, c)).sum() / 6)


    def footing(self):
        """How much of the part lies on the plate, mm2."""
        n, area = self.normals()
        return float(area[(n[:, 2] < -0.999) & (self.corners()[:, :, 2].max(1) < 0.02)].sum())


def flattest(part):
    """The largest flat side the part could stand on: (the direction it faces, its area in mm2)."""
    n, area = part.normals()
    keys, which = np.unique(np.round(n, 2), axis=0, return_inverse=True)
    sums = np.bincount(which.ravel(), area)
    best = (np.array([0.0, 0.0, -1.0]), 0.0)
    for i in np.argsort(-sums)[:60]:
        if sums[i] <= best[1]:
            break
        rows = which.ravel() == i
        way = (n[rows] * area[rows, None]).sum(0)
        way /= np.linalg.norm(way)
        high = part.points @ way
        lies = rows & (high[part.faces].min(1) > high.max() - 0.02)         # only a side with all of the part behind it
        if area[lies].sum() > best[1]:
            best = (way, float(area[lies].sum()))
    return best


def _stl(path):
    raw = Path(path).read_bytes()
    if len(raw) >= 84:
        n = int(np.frombuffer(raw, "<u4", 1, 80)[0])
        if len(raw) >= 84 + 50 * n and n:           # a text STL never has the length its bytes 80 to 84 would ask for
            return np.frombuffer(raw, np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]), n, 84)["v"].astype(float)
    rows = [line.split()[1:4] for line in raw.decode("ascii", "replace").splitlines() if line.strip().lower().startswith("vertex")]
    if not rows or len(rows) % 3:
        raise ValueError(f"{path} is neither a binary nor a text STL")
    return np.array(rows, float).reshape(-1, 3, 3)


def _step(path):
    import meshes
    import solids
    found = meshes.triangles(solids.step(path), off=0.02, turn=0.1)
    return np.asarray(found, float).reshape(-1, 3, 3)


def _turned(tip, turn):
    (a, b), c = np.radians(tip), math.radians(turn)
    x = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    y = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    z = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    return z @ y @ x


def load(path, place):
    path = Path(path)
    kind = path.suffix.lower()
    if kind not in (".stl", ".step", ".stp"):
        raise ValueError(f"{path.name}: only STL and STEP files can be read")
    t = _stl(path) if kind == ".stl" else _step(path)
    t = t * place["scale"]
    if place["tip"] == "flat":
        way = flattest(_joined(path.stem, t))[0]
        side = np.cross(way, [0.0, 0.0, -1.0])
        s, c = np.linalg.norm(side), -way[2]
        if s > 1e-9:
            k = np.array([[0, -side[2], side[1]], [side[2], 0, -side[0]], [-side[1], side[0], 0]]) / s
            t = t @ (np.eye(3) + s * k + (1 - c) * (k @ k)).T
        elif c < 0:
            t = t * [1.0, -1.0, -1.0]
        t = t @ _turned([0.0, 0.0], place["turn"]).T
    else:
        t = t @ _turned(place["tip"], place["turn"]).T
    low, high = t.reshape(-1, 3).min(0), t.reshape(-1, 3).max(0)
    t = t - [(low[0] + high[0]) / 2, (low[1] + high[1]) / 2, low[2]]
    return _joined(path.stem, t)


def _joined(name, t):
    # corners closer than a thousandth of a millimetre are one
    _, first, back = np.unique(np.round(t.reshape(-1, 3), 3), axis=0, return_index=True, return_inverse=True)
    faces = back.reshape(-1, 3)
    faces = faces[(faces[:, 0] != faces[:, 1]) & (faces[:, 1] != faces[:, 2]) & (faces[:, 2] != faces[:, 0])]
    part = Part(name, t.reshape(-1, 3)[first], faces, 0)
    if part.volume() < 0:
        part.faces = part.faces[:, ::-1]
    edges = np.concatenate([part.faces[:, [0, 1]], part.faces[:, [1, 2]], part.faces[:, [2, 0]]])
    way = np.where(edges[:, 0] < edges[:, 1], 1, -1)
    _, which = np.unique(np.sort(edges, axis=1), axis=0, return_inverse=True)
    part.open_edges = int((np.bincount(which.ravel(), weights=way) != 0).sum())
    return part


def finer(part, longest):
    """The same part with no edge longer than this. An edge is always halved in its middle, so that neighbours still meet."""
    points, faces = part.points, part.faces
    while True:
        ends = np.stack([faces, np.roll(faces, -1, axis=1)], axis=2)                    # m x 3 edges x 2
        long = np.linalg.norm(points[ends[:, :, 0]] - points[ends[:, :, 1]], axis=2)
        k = long.argmax(1)
        rows = np.nonzero(long[np.arange(len(faces)), k] > longest)[0]
        if not len(rows):                   # two faces may have halved their edge in different rounds: its middles are one point again
            _, first, back = np.unique(np.round(points, 7), axis=0, return_index=True, return_inverse=True)
            return Part(part.name, points[first], back.ravel()[faces], part.open_edges)
        a, b, c = (faces[rows, (k[rows] + i) % 3] for i in range(3))                    # the long edge runs a to b
        pairs, back = np.unique(np.sort(np.column_stack([a, b]), axis=1), axis=0, return_inverse=True)
        middle = len(points) + back.ravel()
        points = np.concatenate([points, points[pairs].mean(1)])
        keep = np.delete(faces, rows, axis=0)
        faces = np.concatenate([keep, np.column_stack([a, middle, c]), np.column_stack([middle, b, c])])
