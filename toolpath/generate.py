"""A 6-axis tool path for any part: STL or STEP in, curved layers, walls, skins, infill, and the arm's motion out.

    python toolpath/generate.py <part.stl | part.step>                the path, with toolpath/settings.toml
    python toolpath/generate.py <part> --settings=<file.toml>         a job's own settings; what it leaves out is taken from settings.toml
    python toolpath/generate.py <part> --set=layers.lean=0            one setting changed (any number of these); lean 0 is a flat print
    python toolpath/generate.py <part> --out=<folder>                 where to write. Otherwise out/toolpath/<part>

It writes
    path.csv      one row for each point, columns as its first line names them
    path.npz      the same, for programs (one array for each column, and the kinds' names)
    report.json   what was found: the gain over flat layers, what was left out and why
Pictures: python toolpath/draw.py <folder>

How a blocked path is handled, in this order:
  1. The room is measured first: how far the nozzle can lean at each height, with this arm, toolhead and plate. The layers never ask for more.
  2. At each place the nozzle is turned about itself until nothing touches; if no turn helps, it leans a little off square to the layer.
  3. Where the straight way from one line to the next is blocked, or the wrist has to be held another way from there on, the arm leaves the
     print and comes back by a way through the free air. A line in whose middle the hold has to change is parted there.
  4. Where a line is blocked but an upright nozzle would do, the layers are flattened round the place and the part is sliced again.
  5. What is still blocked is cut out of its line, and the report names the place and the thing in the way. The program then ends with 1.

Limits: a layer has one height over each x and y, so nothing is built sideways; no supports are made, but what would need them is reported.
"""

from __future__ import annotations

import copy
import json
import math
import os
import sys
import tempfile
import time
import tomllib
from pathlib import Path

for name in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(name, "4" if __name__ == "__main__" else "1")

import numpy as np  # noqa: E402
import shapely  # noqa: E402

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path[:0] = [p for p in (str(HERE), *(str(REPO / n) for n in ("arm", "sim", "sim/apps", "moves"))) if p not in sys.path]

import engine  # noqa: E402
import layers  # noqa: E402
import machine  # noqa: E402
import part as parts  # noqa: E402
import slicing  # noqa: E402
from workers import side_by_side  # noqa: E402

COLUMNS = ("t_s", "x_mm", "y_mm", "z_mm", "nozzle_x", "nozzle_y", "nozzle_z", "J1_deg", "J2_deg", "J3_deg", "J4_deg", "J5_deg", "J6_deg",
           "plastic_mm3", "width_mm", "thickness_mm", "layer", "kind")
ABOUT = ("t_s: seconds from the start. x, y, z: the nozzle's tip in the arm's frame (origin on the bench under J1, z up). nozzle: the way it points. J1 to J6: joint "
         "angles as in arm/arm.toml. plastic_mm3: laid on the way from the row before to this one, 0 on a travel. width and thickness: the line's. layer: from 0. "
         "kind: the way from the row before to this one")
DETOUR = 4.0            # s: what a way through the free air costs, on which the arm may change its posture
PARTING = 12.0          # s: the same in the middle of a line, which is parted for it
CUBE = 4.0              # mm: how finely the arm's room is explored before the path itself is tried


def settings_of(files=(), changes=()):
    out = tomllib.loads((HERE / "settings.toml").read_text(encoding="utf-8"))
    for f in files:
        for key, value in tomllib.loads(Path(f).read_text(encoding="utf-8")).items():
            if key not in (*out, "tool", "obstacle"):
                raise ValueError(f"{f}: there is no setting called {key}")
            if isinstance(value, dict) and key != "tool":
                wrong = set(value) - set(out[key]) - ({"lean", "flat"} if key == "layers" else set())
                if wrong:
                    raise ValueError(f"{f}: [{key}] has no setting called {', '.join(sorted(wrong))}")
                out[key] |= value
            else:
                out[key] = value
    for change in changes:
        name, _, value = change.partition("=")
        table, _, key = name.partition(".")
        if table not in out or (key not in out[table] and name not in ("layers.lean", "layers.flat")):
            raise ValueError(f"there is no setting called {name}")
        out[table][key] = tomllib.loads(f"v = {value}")["v"]
    out["layers"].setdefault("lean", machine.printer.PRINT["lean"])
    out["layers"].setdefault("flat", machine.printer.PRINT["flat_base"])
    return out


# ---- one layer, in the worker processes


def _slice(job):
    """The area of one layer."""
    faces, points, level_at, level = job
    return slicing.region(slicing.contours(faces, points, level_at, level))


def _lines(job):
    """The lines of layer k in the order they are printed, lifted onto it: [(kind, rows of x, y, z, up x 3, width, thickness, upright distance)], the area too thin for a line, and the layer's volume."""
    near, k, first, line, low, step, top, under, here = job
    regions = {first + i: r for i, r in enumerate(near)}
    count = max(regions) + 1
    islands, lost = slicing.fill([regions.get(i, shapely.MultiPolygon()) for i in range(count)], k, line)
    sheet, out = slicing.Sheet(low, step, top, under), []
    volume = 0.0
    if not regions[k].is_empty:                             # between this layer's two sheets
        x0, y0, x1, y1 = regions[k].bounds
        spots = np.stack(np.meshgrid(np.arange(x0, x1, 0.4) + 0.1, np.arange(y0, y1, 0.4) + 0.1, indexing="ij"), -1).reshape(-1, 2)
        spots = spots[shapely.contains_xy(regions[k], spots[:, 0], spots[:, 1])]
        volume = regions[k].area * float(sheet.lift(spots)[2].mean() if len(spots) else top.mean() - under.mean())
    for kind, q in slicing.ordered(islands, here)[0]:
        q = slicing.spaced(q)
        z, up, high = sheet.lift(q[:, :2])
        out.append((kind, np.column_stack([q[:, :2], z, up, q[:, 2], high * up[:, 2], high])))
    return out, lost, volume


# ---- the whole path

def _way_over(sheet, a, b, lift, step):
    """From the end of one line to the start of the next, `lift` over the layer."""
    n = max(int(math.ceil(np.linalg.norm(b[:2] - a[:2]) / step)), 1)
    s = np.linspace(0, 1, n + 1)[:, None]
    xy = a[:2] + (b[:2] - a[:2]) * s
    z = np.maximum(sheet.lift(xy)[0], a[2] + (b[2] - a[2]) * s[:, 0])
    over = np.column_stack([xy, z + lift])
    rise = max(int(math.ceil(lift / step)), 1)
    first = a[:3] + (over[0] - a[:3]) * np.linspace(0, 1, rise + 1)[1:-1, None]
    last = over[-1] + (b[:3] - over[-1]) * np.linspace(0, 1, rise + 1)[1:, None]
    points = np.concatenate([first, over, last])
    w = np.linspace(0, 1, len(points))[:, None]             # the lean goes over evenly from the one line's to the other's
    ups = a[3:6] * (1 - w) + b[3:6] * w
    return points, ups / np.linalg.norm(ups, axis=1)[:, None]


def _nearest(lines, here):
    """The lines of a layer that was cut: those of one kind that follow each other, taken from the nearest to the next nearest, so that the arm
    does not go over what is in the way for each of them."""
    out = []
    while lines:
        same = next((i for i, line in enumerate(lines) if line[0] != lines[0][0]), len(lines))
        group, lines = lines[:same], lines[same:]
        while group:
            ends = np.array([[q[0, :2], q[-1, :2]] for _, q in group])
            i, back = (0, 0) if here is None else np.unravel_index(np.linalg.norm(ends - here, axis=2).argmin(), (len(group), 2))
            kind, q = group.pop(int(i))
            out.append((kind, q[::-1] if back else q))
            here = out[-1][1][-1, :2]
    return out


class Path_:
    """The whole path as columns. A way from one line to the next belongs to the line it leads to, but its last point is already the line's first."""

    def __init__(self, rows, starts):
        self.rows, self.starts = rows, starts               # starts = for each line, its layer and its number there
        self.points, self.ups, self.laid = rows[:, :3], rows[:, 3:6], rows[:, 8]
        self.kind, self.layer, self.line, self.place = rows[:, 9:13].astype(int).T          # place = which point of its line, -1 on the way to it

    @classmethod
    def through(cls, by_layer, sheets, hop, near):
        """Line after line, each way `hop` over the print; lines nearer to each other than `near` are gone through without lifting."""
        rows, starts, before = [], [], None
        for k, lines in enumerate(by_layer):
            for j, (kind, q) in enumerate(lines):
                if before is not None:
                    if np.linalg.norm(q[0, :3] - before[:3]) < near:
                        p, up = q[:1, :3], q[:1, 3:6]
                    else:
                        p, up = _way_over(sheets[k], before, q[0], hop, 1.5)
                    rows.append(way(p, up, k, len(starts)))
                    rows[-1][-1, 12] = 0
                run = np.linalg.norm(np.diff(q[:, :2], axis=0), axis=1)
                area = q[:, 6] * q[:, 8]
                laid = np.concatenate([[0.0], run * (area[1:] + area[:-1]) / 2])
                body = np.column_stack([q[:, :8], laid, np.full(len(q), kind), np.full(len(q), k), np.full(len(q), len(starts)), np.arange(len(q))])
                rows.append(body if before is None else body[1:])
                before = q[-1]
                starts.append((k, j))
        return cls(np.concatenate(rows), starts)


def way(points, ups, layer, line):
    """Rows of a path on which nothing is laid."""
    n = len(points)
    return np.column_stack([points, ups, np.zeros((n, 4)), np.full(n, layer), np.full(n, line), np.full(n, -1)])


def _names(path):
    """One number for each row that says where it is, to 0.001 mm, and whether a line is there or a way."""
    x, y, z = ((path.points * 1000).round().astype(np.int64) + 2**19).T
    return ((x << 41) | (y << 21) | (z << 1)) + (path.place >= 0)


def _by_layer(layer, most):
    """Stretches of the path that lie in one layer and are no longer than `most`."""
    cuts = np.concatenate([[0], np.nonzero(np.diff(layer))[0] + 1, [len(layer)]])
    return [(a, min(a + most, end)) for start, end in zip(cuts, cuts[1:]) for a in range(start, end, most)]


def dislike(rows):
    """How little a print likes these ways to hold the nozzle, as seconds for 100 mm of path, so that a change of hold is only made when it lasts."""
    limits = engine.ARM.limits
    near_end = np.maximum(np.abs(rows[:, :6] - limits.mean(1)) / (np.ptp(limits, axis=1) / 2) - 0.7, 0.0).max(1)
    straight = np.maximum(math.radians(12.0) - np.abs(rows[:, 4]), 0.0)                     # J4 and J6 in one line
    return 10.0 * near_end + 2.0 * straight + 2.0 * np.linalg.norm(rows[:, 7:9], axis=1) + np.maximum(2.0 - rows[:, 9], 0.0)


def motion_of(stands, way, kind, layer, speed, tip, **columns):
    """A print's points as one motion: layer after layer, each from rest to rest, and none quicker than the one below takes to set. way = six angles or a pose for each point, kind = places in
    slicing.KINDS, speed = the settings' [speed]. Its column `grown` says up to which layer the print stands: a layer is there from the beginning of its first line."""
    wanted = np.array([speed["travel"], speed["outer"], speed["inner"], speed["skin"], speed["infill"]])[kind]
    wanted = np.where((layer == layer[0]) & (kind > 0), np.minimum(wanted, speed["first"]), wanted)
    motion, begins = engine.Motion(stands, tip, grown=int(layer[0]), **columns), 0
    for ends in [*(np.nonzero(np.diff(layer))[0]).tolist(), len(layer) - 1]:
        if ends > begins:
            motion.along(way[begins:ends + 1], wanted[begins + 1:ends + 1], gentle=speed["acceleration"], seconds=speed["layer_time"])
        begins = ends
    motion.columns["grown"] = np.maximum.accumulate(np.where(kind > 0, layer, layer[0])).tolist()
    return motion.has(grown=int(layer[-1]))


def pieces(path, most=2000):
    """A print's path cut where the arm stands, as at the end of each layer, so that many can try it side by side."""
    out, begins = [], 0
    for ends in (np.nonzero(~path.rates[:, 1].any(1))[0] + 1).tolist():
        if ends - begins >= most or ends == len(path) - 1:
            out.append(path.part(begins, ends))
            begins = ends
    return out


class Job:
    def __init__(self, path, set_, workers=None, say=print):
        self.set, self.say, self.clock = set_, say, time.time()
        self.part = parts.load(path, set_["place"])
        self.grids = layers.prepared(self.part, set_["layers"])
        fine, _, low, step = self.grids[-1]
        self.grid = (low, step, self.grids[-1][1].shape)
        self.fine = fine
        size = self.part.size
        self.told(f"{self.part.name}: {size[0]:.1f} x {size[1]:.1f} x {size[2]:.1f} mm, {self.part.volume() / 1000:.2f} cm3, on {self.part.footing():.0f} mm2 of the plate")
        tip, flat = parts.flattest(self.part)
        if flat > 1.5 * self.part.footing():
            self.told(f"it would stand on {flat:.0f} mm2 if it were laid on its largest flat side: --set=place.tip='flat'")
        if self.part.open_edges:
            self.told(f"its skin is open or crossed at {self.part.open_edges} edges; layers through them may come out wrong")
        plate = machine.printer.PLATE["size"]
        if (np.abs(self.part.points[:, :2]).max(0) + np.abs(set_["place"]["at"]) > np.array(plate) / 2).any():
            raise ValueError(f"the part does not fit on the plate of {plate[0]:.0f} x {plate[1]:.0f} mm where place.at puts it")
        self.kept = tempfile.TemporaryDirectory(prefix="toolpath-")
        compiled = Path(self.kept.name) / "model.mjb"
        self.machine = machine.Machine(set_, self.grid)             # what is wrong with a toolhead or an obstacle shows here, not in a worker
        self.machine.save(compiled)
        workers = workers or max(min((os.cpu_count() or 4) // 2, 16), 1)
        self.pool = side_by_side(workers, initializer=machine.begin, initargs=(set_, self.grid, compiled))
        self.report = {"part": self.part.name, "size_mm": size.round(2).tolist(), "volume_mm3": round(self.part.volume(), 1), "open_edges": self.part.open_edges}

    def told(self, text):
        self.say(f"{time.time() - self.clock:6.1f} s  {text}")

    def room(self):
        """How far the nozzle can lean at each height: heights and leans, and what stops it."""
        most = self.set["layers"]["lean"]
        leans = [0.0, *np.arange(5.0, most, 5.0), most] if most > 0 else [0.0]
        top = self.part.size[2]
        heights = np.unique(np.concatenate([[self.set["line"]["height"]], np.array([0.5, 1, 1.5, 2, 3, 4, 6, 9, 13, 18, 25, 35, 50, 70, 100, 140, 200]), [top]]))
        heights = heights[heights <= top + 1e-6]
        half = self.part.size[:2] / 2
        spots = [(0.0, 0.0), *((sx * half[0], sy * half[1]) for sx in (-1, 1) for sy in (-1, 1))]
        jobs = [(float(h), float(a), spots) for h in heights for a in leans]
        found = list(self.pool.map(machine.room, jobs))
        use, stops = [], {}
        for i in range(len(heights)):
            row = found[i * len(leans):(i + 1) * len(leans)]
            good = next((j for j, what in enumerate(row) if what), len(leans))
            if good < len(leans):
                stops[row[good]] = stops.get(row[good], 0) + 1
            use.append(leans[max(good - 1, 0)])
        self.report["room_to_lean"] = [{"height_mm": round(float(h), 1), "lean_deg": float(a)} for h, a in zip(heights, use)]
        self.told(f"room to lean: {', '.join(f'{a:.0f} deg at {h:.0f} mm' for h, a in zip(heights, use) if h in (1, 3, 9, 25, 50, 100))}"
                  + (f"; less than asked for because of {', '.join(stops)}" if stops else ""))
        return heights, np.array(use)

    def slice(self, held):
        set_, line = self.set, self.set["line"]
        heights, use = self.lean_room
        self.field = field = layers.shape(self.grids, set_["layers"], line, lambda z: np.interp(z, heights, use), held)
        level = field.at(self.fine.points)
        count = max(int(math.ceil(level.max() / line["height"] - 0.5)), 1)
        regions = self._regions(level, count)
        tops = [np.zeros(field.level.shape[:2])] + [field.heights((k + 1) * line["height"]) for k in range(count)]
        self.sheets = [slicing.Sheet(field.low, field.step, tops[k + 1], tops[k]) for k in range(count)]
        self.cubes, self.asked, self.learned, self.tried, self.detours = {}, {}, set(), {}, {}
        reach = line["skins"]
        jobs = []
        for k in range(count):
            first = max(k - reach, 0)
            jobs.append((regions[first:k + reach + 1], k, first, line, field.low, field.step, tops[k + 1], tops[k], np.zeros(2)))
        found = list(self.pool.map(_lines, jobs, chunksize=4))
        self.lines = [f[0] for f in found]
        whole, volume = sum(f[2] for f in found), self.part.volume()
        self.report["layers_volume_share"] = round(whole / volume, 4)
        if abs(whole / volume - 1) > 0.03:                  # the layers have to add up to the part, or some of it was lost
            raise RuntimeError(f"the layers add up to {100 * whole / volume:.1f} % of the part's volume. Its skin is damaged ({self.part.open_edges} open or crossed edges); repair the file")
        self._printed(regions, tops)
        self._holes(regions, found)

    def _regions(self, level, count):
        """Each layer's area. Only the triangles a layer can meet are sent to it."""
        faces, points, h = self.fine.faces, self.fine.points, self.set["line"]["height"]
        low, high = level[faces].min(1), level[faces].max(1)
        order = np.argsort(low)
        sent = []
        longest = (high - low).max()
        for k in range(count):
            at = (k + 0.5) * h
            a, b = np.searchsorted(low[order], [at - longest - 1e-9, at], side="right")
            rows = order[a:b][high[order[a:b]] >= at]
            used, back = np.unique(faces[rows], return_inverse=True)
            sent.append((back.reshape(-1, 3), points[used], level[used], at))
        return list(self.pool.map(_slice, sent, chunksize=4))

    def _printed(self, regions, tops):
        """The print's height over the grid after each layer."""
        low, step, n = self.grid
        x, y = (low[i] + step * np.arange(n[i]) for i in (0, 1))
        gx, gy = np.meshgrid(x, y, indexing="ij")
        now, self.grown = np.zeros(n[:2]), []
        for r, top in zip(regions, tops[1:]):
            if not r.is_empty:
                wide = r.buffer(step / 2)
                shapely.prepare(wide)
                now = np.where(shapely.contains_xy(wide, gx, gy), np.maximum(now, top), now)
            self.grown.append(now)

    def _holes(self, regions, found):
        """What cannot be printed well whichever way the nozzle goes: parts begun in the air, places too thin for a line."""
        h, w = self.set["line"]["height"], self.set["line"]["width"]
        floating = []
        for k in range(1, len(regions)):
            for p in slicing._polygons(regions[k]):
                if p.area > w * w and not p.intersects(regions[k - 1]):
                    c = p.representative_point()
                    floating.append({"at_mm": [round(c.x, 1), round(c.y, 1), round(float(self.sheets[k].lift(np.array([[c.x, c.y]]))[0][0]), 1)], "area_mm2": round(p.area, 2)})
        self.report["begins_in_the_air"] = floating
        self.report["too_thin_mm3"] = round(sum(f[1] for f in found) * h, 2)

    def _stations(self, path):
        """The rows at which a pose is chosen, those at which the path is tried while searching, and the way run up to each row. Both are counted
        from the start of each line, so that they stay the same places when another line changes."""
        run = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(path.points, axis=0), axis=1))])
        first = np.concatenate([[True], np.diff(2 * path.line + (path.place >= 0)) != 0])
        since = run - run[np.maximum.accumulate(np.where(first, np.arange(len(run)), 0))]
        station = self.set["search"]["station"]
        marks = [np.nonzero(first | np.concatenate([[True], np.diff(np.floor(since / each)) != 0]) | (np.arange(len(run)) == len(run) - 1))[0]
                 for each in (station, station / 2)]
        return marks[0], np.union1d(*marks), run

    def _options(self, path, rows):
        """Every pose for the points in these rows, in the path's order. A place asked about once is remembered until the part is sliced again."""
        places = _names(path)[rows].tolist()
        new = {place: i for i, place in zip(rows.tolist(), places) if place not in self.asked}
        if new:
            self.asked |= dict(zip(new, self._ask_arm(path, path.ups, np.array(list(new.values())))))
        return [self.asked[place] for place in places]

    def _ask_arm(self, path, ups, rows):
        jobs = [(self.grown[path.layer[rows[a]]], path.points[rows[a:b]], ups[rows[a:b]], path.place[rows[a:b]] >= 0) for a, b in _by_layer(path.layer[rows], 16)]
        return [o for found in self.pool.map(machine.options, jobs, chunksize=2) for o in found]

    def _confirm(self, path, rows, ups, bearings):
        """The angles at these points of the path as it is planned, and what touches: {row: what}. A point held the same way as before is not tried twice."""
        same = [row.tobytes() for row in np.column_stack([path.points[rows], ups[rows], bearings[rows] % (2 * math.pi)]).round(5) + 0.0]
        new = np.array([i for i, key in enumerate(same) if key not in self.tried], int)
        if len(new):
            q, touching = self._try(path, rows[new], ups, bearings)
            self.tried |= {same[i]: (angles, touching.get(int(rows[i]))) for i, angles in zip(new, q)}
        found = [self.tried[key] for key in same]
        return np.array([angles for angles, _ in found]).reshape(-1, 6), {int(i): what for i, (_, what) in zip(rows, found) if what}

    def _try(self, path, rows, ups, bearings):
        cuts = _by_layer(path.layer[rows], 60)
        jobs = [(self.grown[path.layer[rows[a]]], path.points[rows[a:b]], ups[rows[a:b]], bearings[rows[a:b]]) for a, b in cuts]
        q, touching = np.zeros((len(rows), 6)), {}
        for (a, b), (angles, seen) in zip(cuts, self.pool.map(machine.confirm, jobs, chunksize=2)):
            q[a:b] = angles
            touching |= {int(rows[a + i]): what for i, what in seen.items()}
        return q, touching

    def _ask(self, path, rows):
        """What the arm can do in the cubes of 4 mm these stations lie in, asked once for each cube and kept until the part is sliced again:
        each station's cube in self.cubes, whose entries are (poses, what is in the way)."""
        keys = np.column_stack([np.floor(path.points[rows] / CUBE), path.place[rows] < 0]).astype(int)
        first, which = np.unique(keys, axis=0, return_inverse=True)
        which = which.ravel()
        order = rows[np.argsort(which, kind="stable")]
        ends = np.cumsum(np.bincount(which))
        members = {tuple(k): order[a:b] for k, a, b in zip(first.tolist(), np.concatenate([[0], ends[:-1]]), ends)}
        new = {k: g for k, g in members.items() if k not in self.cubes}
        for pick in (lambda g: g[len(g) // 2], lambda g: g[0], lambda g: g[-1]):        # the cube counts as blocked if all three are
            asked = {int(pick(g)): k for k, g in new.items() if k not in self.cubes or self.cubes[k][1]}
            if asked:
                rows_ = np.array(sorted(asked))
                for i, answer in zip(rows_.tolist(), self._options(path, rows_)):
                    self.cubes[asked[i]] = answer
        return [tuple(k) for k in keys.tolist()]

    def plan(self):
        """Which way the nozzle is held along the path. A pose is chosen for each small cube the path runs through, all of them together, and the path
        is tried with it. Where something touches, the places round it are looked at one by one, and the choice is made again for that stretch.
        True if all is well (self.path, self.q, self.ups are the result), else what has to change first: (what, the path, {row or line: why})."""
        path = Path_.through(self.lines, self.sheets, self.set["speed"]["hop"], 1.5 * self.set["line"]["width"])
        at, often, run = self._stations(path)
        on = path.place >= 0
        keys = dict(zip(at[on[at]].tolist(), self._ask(path, at[on[at]])))
        blocked = {i: self.cubes[k][1] for i, k in keys.items() if self.cubes[k][1]}
        if blocked:                                                 # the ways between the lines change with them, so they are looked at after
            return "blocked", path, blocked
        keys |= zip(at[~on[at]].tolist(), self._ask(path, at[~on[at]]))
        visits = np.nonzero([True] + [keys[a] != keys[b] or path.line[a] != path.line[b] for a, b in zip(at[1:].tolist(), at[:-1].tolist())])[0]
        middles = at[(visits + np.concatenate([visits[1:], [len(at)]]) - 1) // 2]
        poses = {int(i): self.cubes[keys[int(i)]][0] for i in middles}
        known = np.nonzero(np.isin(_names(path), list(self.learned)))[0]        # what was found out before a line was cut or parted
        poses |= {int(i): rows for i, (rows, _) in zip(known, self._options(path, known))}
        firsts, lasts = (np.nonzero(on & (np.diff(np.where(on, path.line, -1), **end) != 0))[0] for end in ({"prepend": -1}, {"append": -1}))
        taken, leaps, near, dead = {}, {}, None, np.zeros(len(run), bool)       # dead = what will be cut out: no longer looked at
        for turn in range(12):
            self._choose(path, run, poses, taken, leaps, near)
            bearing, by, bounds = self._led(path, run, taken, leaps, max(3 - turn, 0))
            ups = np.where(np.abs(by).sum(1, keepdims=True) > 1e-9, machine.tilted(path.ups, by), path.ups)
            given = np.zeros(len(run), bool)                        # the ways that go through the air instead
            for s in bounds[1:]:
                given[s:s + int(np.argmax(on[s:]))] = True
            _, touching = self._confirm(path, often[~(given | dead)[often]], ups, bearing)
            if not touching:                                        # clean at every few points: now every point of it
                q, touching = self._confirm(path, np.nonzero(~(given | dead))[0], ups, bearing)
                if not touching and blocked:
                    return "blocked", path, blocked
                if not touching:
                    finer, touching = self._finer(path, q, bearing, by, given, bounds)
                    if not touching:
                        return self._joined(*finer)
            some = np.array(sorted(touching))
            some = some[np.unique(np.floor(run[some] / (6.0 / (turn + 1))), return_index=True)[1]]       # first every few mm, then closer
            k = np.searchsorted(run[some], run[at])
            away = np.minimum(np.abs(run[at] - run[some[np.clip(k - 1, 0, len(some) - 1)]]), np.abs(run[at] - run[some[np.clip(k, 0, len(some) - 1)]]))
            looked = np.union1d(some, at[(away <= 4.0 * turn) & ~dead[at]])
            answers = self._options(path, looked)                   # what is seen at the place itself counts more than its cube
            poses |= {int(i): rows for i, (rows, _) in zip(looked, answers)}
            for i, what in ((int(i), what) for i, (_, what) in zip(looked, answers) if what and on[i]):
                blocked[i] = what
                a, b = np.searchsorted(run, [run[i] - self.wide, run[i] + self.wide])
                dead[a:b] |= (path.line[a:b] == path.line[i]) & on[a:b]
            ways = np.nonzero(~on)[0]                               # a way changes with either of its ends
            dead[ways] = dead[firsts[path.line[ways]]] | dead[lasts[path.line[ways] - 1]]
            for kept in (poses, taken, leaps):
                for i in [i for i in kept if dead[i] or (kept is leaps and dead[kept[i]])]:
                    del kept[i]
            self.learned |= set(_names(path)[looked].tolist())
            near = looked
        return "blocked", path, blocked | {i: touching[i] for i in some.tolist()}           # no way through for these: they are given up

    def _choose(self, path, run, poses, taken, leaps, near):
        """Choose a pose for each row in `poses`, or only round the rows `near`, the rest staying as it is: into taken, {row: pose}, and leaps, {row the arm
        comes to through the air: the row it comes from}."""
        rows = np.array(sorted(poses))
        on, number, count = path.place[rows] >= 0, path.line[rows], np.arange(len(rows))
        leap = np.where(on, np.concatenate([[-1], np.maximum.accumulate(np.where(on, count, -1))[:-1]]), -1)
        price = np.where(number[leap] == number, PARTING, DETOUR)
        fixed = np.nonzero(on & np.isin(rows, list(taken)) & ~np.isin(rows, [] if near is None else near))[0]
        todo = [(0, len(rows), None)] if near is None else [(i, i + 1, 30) for i in np.searchsorted(rows, near).tolist()]
        while todo:
            a, b, wide = todo.pop(0)
            if wide:                                                # between two places whose poses stay
                a, b = np.searchsorted(fixed, [a - wide, b + wide])
                a, b = fixed[a - 1] if a else 0, fixed[b] + 1 if b < len(fixed) else len(rows)
                while todo and todo[0][0] < b:                      # what lies in this stretch is seen to with it
                    todo.pop(0)
            options = [poses[int(i)] for i in rows[a:b]]
            if a > 0:
                options[0] = taken[int(rows[a])][None]
            if b < len(rows):
                options[-1] = taken[int(rows[b - 1])][None]
            far = np.diff(run[rows[a:b]], prepend=run[rows[a]]) / 100.0
            states, over = engine.choose([np.degrees(o[:, :6]) for o in options], [f * dislike(o) for f, o in zip(far, options)], far[1:], np.where(leap[a:b] >= a, leap[a:b] - a, -1), price[a:b])
            if wide and wide < 1000 and any(price[a + i] == PARTING and int(rows[a + i]) not in leaps for i in over):
                todo.insert(0, (a, b, wide * 6))                    # before a line is parted: does it help to change more?
                continue
            for i, state in enumerate(states):
                taken.pop(int(rows[a + i]), None)
                if i:
                    leaps.pop(int(rows[a + i]), None)
                if state >= 0:
                    taken[int(rows[a + i])] = options[i][state]
            leaps |= {int(rows[a + i]): int(rows[leap[a + i]]) for i in over}

    def _led(self, path, run, taken, leaps, softly):
        """The bearing and the lean off square for each row, led softly from pose to pose, and the rows from which the hold may be another one."""
        rows = np.array(sorted(taken))
        states = np.array([taken[int(i)] for i in rows])
        bearing, by = np.zeros(len(run)), np.zeros((len(run), 2))
        bounds = [0]
        for i, before in sorted(leaps.items()):
            bounds.append((before + i + 1) // 2 if path.line[before] == path.line[i] else int(np.searchsorted(path.line, path.line[i])))
        for a, b in zip(bounds, [*bounds[1:], len(run)]):
            i, j = np.searchsorted(rows, [a, b])
            bearing[a:b] = np.interp(run[a:b], run[rows[i:j]], engine.smoothed(np.unwrap(states[i:j, 6]), softly))
            for c in (0, 1):
                by[a:b, c] = np.interp(run[a:b], run[rows[i:j]], engine.smoothed(states[i:j, 7 + c], min(softly, 1)))
        return bearing, by, bounds

    def _finer(self, path, q, bearing, by, given, bounds):
        """Put more rows in where the joints turn so much between two that the tip would leave its line: what _joined needs, and what touches at the new rows."""
        angles = np.zeros((len(given), 6))
        angles[~given] = q
        apart = given[1:] | given[:-1]
        apart[np.array(bounds[1:], int) - 1] = True                  # held another way from there on
        a, b = angles[:-1][~apart], angles[1:][~apart]
        tips = lambda q: engine.points(np.degrees(q), self.machine.arm)
        off = np.linalg.norm(tips((a + b) / 2) - (tips(a) + tips(b)) / 2, axis=1)
        n = np.ones(len(given), int)                                # each row, and those put in before it
        n[1:][~apart] = np.maximum(np.ceil(np.sqrt(off / engine.TRUE)), 1).astype(int)
        to, last = np.repeat(np.arange(len(n)), n), np.cumsum(n) - 1
        part = ((np.arange(len(to)) - last[to]) / n[to] + 1)[:, None]
        mixed = lambda v: v[np.maximum(to - 1, 0)] * (1 - part) + v[to] * part
        rows = path.rows[to].copy()
        rows[:, :8] = mixed(path.rows[:, :8])
        rows[:, 3:6] /= np.linalg.norm(rows[:, 3:6], axis=1)[:, None]
        rows[:, 8] /= n[to]
        new = Path_(rows, path.starts)
        by, bearing = mixed(by), mixed(bearing[:, None])[:, 0]
        put_in = part[:, 0] < 1 - 1e-9
        ups = np.where(np.abs(by).sum(1, keepdims=True) > 1e-9, machine.tilted(new.ups, by), new.ups)
        all_ = np.zeros((len(to), 6))
        all_[last] = angles
        all_[put_in], touching = self._confirm(new, np.nonzero(put_in)[0], ups, bearing)
        given = given[to]
        self.report["rows_put_in"] = int(put_in.sum())
        return (new, all_[~given], ups, bearing, by, given, [0, *last[np.array(bounds[1:], int)].tolist()]), {int(to[i]): what for i, what in touching.items()}

    def _joined(self, path, q, ups, bearing, by, given, bounds):
        """Put the ways through the air into the path."""
        angles = np.zeros((len(given), 6))
        angles[~given] = q
        off = np.degrees(np.arctan(np.linalg.norm(by, axis=1)))
        whole = np.column_stack([path.rows[:, :3], ups, path.rows[:, 6:], angles, off, bearing])

        def held(row, other):                                       # a point of the path, held as another one is; None if something touches
            up, turn = np.array(ups), np.array(bearing)
            up[row], turn[row] = machine.tilted(path.ups[row], by[other]), bearing[other]
            angles_, touching = self._confirm(path, np.array([row]), up, turn)
            return None if touching else np.concatenate([path.points[row], up[row], path.rows[row, 6:], angles_[0], [off[other], turn[row]]])

        pieces, jobs, last, apart = [], [], 0, []
        for s in bounds[1:]:
            pieces.append(whole[last:s])
            start = whole[s - 1]
            if path.place[s] <= 0:
                last = s + int(np.argmax(path.place[s:] >= 0))
                goal = whole[last]
            else:                                                   # a line is parted: both pieces get the point between them if both holds are free there
                last, goal = s, held(s - 1, s)
                if goal is None:
                    last, goal, longer = s + 1, whole[s].copy(), held(s, s - 1)
                    if longer is not None:
                        pieces[-1] = np.vstack([pieces[-1], longer])
                        start = longer
                    elif np.linalg.norm(goal[:3] - start[:3]) > self.set["line"]["width"]:
                        apart.append(s)
                goal[8:10] = 0.0                                    # come to, not laid
            jobs.append((self.grown[path.layer[s]], *((end[:3], end[3:6], end[20]) for end in (start, goal))))
            pieces.append(goal[None] if path.place[s] > 0 else whole[:0])
        names = [np.hstack([v for end in job[1:] for v in end] + [path.layer[s]]).round(4).tobytes() for job, s in zip(jobs, bounds[1:])]
        new = {name: job for name, job in zip(names, jobs) if name not in self.detours}
        self.detours |= zip(new, self.pool.map(machine.detour, new.values()))
        failed = [(s, *self.detours[name][1:]) for s, name in zip(bounds[1:], names) if self.detours[name][0] is None]
        if failed:
            lines = {int(path.line[s]) - (1 if side == 0 else 0): what for s, side, what in failed if path.place[s] <= 0}
            return ("shut", path, lines) if lines else ("blocked", path, {s: what for s, _, what in failed})
        out = []
        for i, piece in enumerate(pieces):                          # a stretch of the path, what follows a parting, a stretch ...
            out.append(piece)
            if i % 2 == 0:
                s, (turned, points, up) = bounds[i // 2 + 1], self.detours[names[i // 2]]
                out.append(np.column_stack([way(points, up, path.layer[s], path.line[s]), turned, np.zeros((len(points), 2))]))
        whole = np.concatenate([*out, whole[last:]])
        self.path, self.q, self.off_square = Path_(whole[:, :13], path.starts), whole[:, 13:19], whole[:, 19]
        self.ups = self.path.ups
        self.report["ways_through_the_air"] = len(jobs)
        for s in apart:
            self.left_out.append({"what": "the wrist has to change its hold", "mm3": float(path.laid[s]), "low": path.points[s - 1:s + 1].min(0), "high": path.points[s - 1:s + 1].max(0)})
        return True

    def run(self):
        self.lean_room = self.room()
        if self.lean_room[1].max() == 0 and self.set["layers"]["lean"] > 0:
            self.told("this toolhead has no room to lean anywhere on this part: the layers stay flat")
        spots, self.left_out = [], []
        self.slice(None)
        self.told(f"{len(self.lines)} layers, {sum(map(len, self.lines))} lines")
        self.wide = 1.5 * CUBE                                      # mm to each side of a blocked place that are cut out with it
        while (found := self.plan()) is not True:
            what, path, places = found
            names = {}
            for name in places.values():
                names[name] = names.get(name, 0) + 1
            self.told(f"{len(places)} {'lines shut in' if what == 'shut' else 'places blocked'} by {', '.join(sorted(names, key=names.get, reverse=True)[:3])}")
            if what == "shut":
                self._cut(path, {int(np.nonzero(path.line == n)[0][-1]): name for n, name in places.items()}, whole=True)
                continue
            leaning = np.array([i for i in places if path.ups[i, 2] < math.cos(math.radians(1.0))], int)
            if len(leaning) and len(spots) < self.set["search"]["rounds"] and not self.left_out:
                some = np.sort(leaning)[:: max(len(leaning) // 200, 1)]
                upright = np.tile([0.0, 0.0, 1.0], (len(path.ups), 1))
                helped = np.array([i for i, (rows, _) in zip(some, self._ask_arm(path, upright, some)) if len(rows)], int)
                if len(helped) > 0.5 * len(some):                   # else most of it is blocked however flat the layers are
                    spots.append(np.unique(np.round(path.points[helped] / 4.0), axis=0) * 4.0)
                    self.slice(self._held(spots))
                    self.told(f"layers flattened round {len(spots[-1])} places and sliced again")
                    continue
            self._cut(path, places)
            if not any(self.lines):
                raise RuntimeError(f"nothing can be printed here: everything is blocked by {next(iter(places.values()))}")
        self.told("every point of the path tried with the print as it is then: nothing touches")
        self._finish(len(spots))
        stages = lambda piece: {int(k): self.grown[k] for k in np.unique(piece.columns["grown"])}
        self.wrong = next((v.words for v in self.pool.map(machine.tries, [(stages(p), p) for p in pieces(self.way)]) if not v.ok), "")
        self.report["wrong"] = self.wrong
        self.told(f"tried as the arm will go it: {self.wrong or 'nothing against it'}")
        self.pool.shutdown()
        return self.report

    def _cut(self, path, stuck, whole=False):
        """Take the blocked stretches out of their lines, self.wide to each side of a blocked place, and keep the pieces that are left."""
        by_line = {}
        for i, what in stuck.items():
            by_line.setdefault(int(path.line[i]), []).append((int(path.place[i]), what))
        pieces = {}
        for number, places in by_line.items():
            k, j = path.starts[number]
            kind, q = self.lines[k][j]
            run = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(q[:, :3], axis=0), axis=1))])
            keep = np.zeros(len(q), bool) if whole else np.ones(len(q), bool)
            for i, _ in places:
                keep &= np.abs(run - run[max(i, 0)]) > self.wide
            cuts = np.nonzero(np.diff(keep.astype(int)))[0] + 1
            parts_ = [p for p, use in zip(np.split(np.arange(len(q)), cuts), keep[np.concatenate([[0], cuts])]) if use and len(p) > 1 and run[p[-1]] - run[p[0]] > 2.0]
            pieces[k, j] = [(kind, q[p]) for p in parts_]
            lost = np.setdiff1d(np.arange(len(q)), np.concatenate(parts_) if parts_ else [])
            long = run[-1] - sum(run[p[-1]] - run[p[0]] for p in parts_)
            self.left_out.append({"what": max((w for _, w in places), key=[w for _, w in places].count), "mm3": float(long * (q[:, 6] * q[:, 8]).mean()),
                                  "low": q[lost, :3].min(0), "high": q[lost, :3].max(0)})
        before = None
        for k, lines in enumerate(self.lines):
            if any(k == cut for cut, _ in pieces):
                self.lines[k] = lines = _nearest([p for j, line in enumerate(lines) for p in pieces.get((k, j), [line])], before)
            before = lines[-1][1][-1, :2] if lines else before

    @staticmethod
    def _held(spots):
        def held(points):
            out = np.ones(len(points))
            for s in spots:
                from scipy.spatial import cKDTree
                d = cKDTree(s).query(points)[0]
                out *= 1 - 0.6 * np.exp(-(d / 10.0) ** 2)
            return out
        return held

    def _finish(self, flattened):
        path, set_ = self.path, self.set
        angles = np.degrees(self.q)
        self.way = motion_of(angles[0], angles, path.kind, path.layer, set_["speed"], self.machine.tip).path()
        self.t = self.way.t
        dt = np.diff(self.t)
        run = np.linalg.norm(np.diff(path.points, axis=0), axis=1)
        laying = path.kind[1:] > 0
        thick = path.rows[1:, 7][laying]
        line = set_["line"]
        r = self.report
        name = lambda c: c["what"].split(" / ")[-1]                 # the thing in the way, whatever part of the arm it stopped
        r |= {"layers": len(self.lines), "points": len(path.rows), "plastic_mm3": round(float(path.laid.sum()), 1),
              "metres_laid": round(float(run[laying].sum()) / 1000, 2), "metres_travelled": round(float(run[~laying].sum()) / 1000, 2),
              "minutes": round(float(self.t[-1]) / 60, 1), "mm_s_while_laying": round(float(run[laying].sum() / dt[laying].sum()), 1),
              "against_flat_layers": layers.report(self.field, self.fine, set_["layers"], line),
              "lean_deg": round(float(np.degrees(np.arccos(np.clip(self.ups[path.kind > 0, 2], -1, 1))).max()), 1),
              "off_square_deg": round(float(self.off_square.max()), 1),
              "outside_thickness_share": round(float((run[laying] * ((thick < line["thinnest"] - 1e-3) | (thick > line["thickest"] + 1e-3))).sum() / run[laying].sum()), 4),
              "joints_deg": {f"J{j + 1}": [round(float(v), 1) for v in np.degrees([self.q[:, j].min(), self.q[:, j].max()])] for j in range(6)},
              "flattened_times": flattened,
              "left_out": [{"in_the_way": what, "mm3": round(sum(c["mm3"] for c in cuts), 1), "from_mm": np.min([c["low"] for c in cuts], 0).round(1).tolist(),
                            "to_mm": np.max([c["high"] for c in cuts], 0).round(1).tolist()}
                           for what in sorted({name(c) for c in self.left_out}) for cuts in [[c for c in self.left_out if name(c) == what]]]}

    def save(self, folder):
        path = self.path
        write(folder, self.t, path.points + self.machine.origin, -self.ups, self.q, path.laid, path.rows[:, 6], path.rows[:, 7], path.layer, path.kind, self.report, self.set)


def write(folder, t, tip, nozzle, q, plastic, width, thickness, layer, kind, report, set_):
    """A path as every program here takes it: path.csv, path.npz and report.json. One row for each point; q in radians, kind = places in slicing.KINDS."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    table = np.column_stack([t, tip, nozzle, np.degrees(q), plastic, width, thickness, layer])
    with open(folder / "path.csv", "w", encoding="utf-8", newline="\n") as f:
        f.write(",".join(COLUMNS) + "\n")
        for row, name in zip(table, np.array(slicing.KINDS)[kind]):
            f.write("%.3f,%.3f,%.3f,%.3f,%.5f,%.5f,%.5f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.5f,%.3f,%.3f,%d," % tuple(row) + name + "\n")
    np.savez_compressed(folder / "path.npz", kind=kind, kind_names=np.array(slicing.KINDS), **{c: table[:, i] for i, c in enumerate(COLUMNS[:-1])})
    (folder / "report.json").write_text(json.dumps({**report, "columns": ABOUT, "settings": set_}, indent=1), encoding="utf-8")


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    files = [a for a in sys.argv[1:] if not a.startswith("--")]
    options = [a[2:].partition("=")[::2] for a in sys.argv[1:] if a.startswith("--")]
    if len(files) != 1 or {k for k, _ in options} - {"settings", "set", "out"}:
        print(__doc__)
        return 2
    set_ = settings_of([v for k, v in options if k == "settings"], [v for k, v in options if k == "set"])
    out = Path(dict(options).get("out", REPO / "out" / "toolpath" / Path(files[0]).stem))
    try:
        job = Job(files[0], copy.deepcopy(set_))
        r = job.run()
    except (ValueError, RuntimeError) as e:
        print(f"No path: {e}")
        return 1
    job.save(out)
    flat, curved = r["against_flat_layers"]["flat"], r["against_flat_layers"]["curved"]
    job.told(f"{r['points']} points, {r['metres_laid']} m of line, {r['plastic_mm3'] / 1000:.2f} cm3 of plastic, {r['minutes']:.0f} minutes at {r['mm_s_while_laying']:.0f} mm/s on average")
    print(f"  Against flat layers: step edges on gentle tops {flat['steps_on_tops_mm']:.0f} -> {curved['steps_on_tops_mm']:.0f} mm, overhang past "
          f"{set_['layers']['overhang']:.0f} deg {flat['overhang_mm2']:.0f} -> {curved['overhang_mm2']:.0f} mm2.")
    print(f"  The nozzle leans up to {r['lean_deg']:.0f} deg, up to {r['off_square_deg']:.0f} off square to its layer. {100 * r['outside_thickness_share']:.1f} % of the lines are outside the thickness asked for.")
    for f in r["begins_in_the_air"]:
        print(f"  Needs a support: {f['area_mm2']} mm2 begin in the air at {f['at_mm']}.")
    if r["too_thin_mm3"] > 0.5:
        print(f"  Too thin for a line, and not printed: {r['too_thin_mm3']} mm3.")
    for f in r["left_out"]:
        print(f"  LEFT OUT: {f['mm3']} mm3 between {f['from_mm']} and {f['to_mm']} (from the part's middle on the plate). In the way: {f['in_the_way']}.")
    if job.wrong:
        print(f"  The arm must not run this: {job.wrong}")
    print(f"  Verdict: {'FAIL' if job.wrong else 'NOT the whole part' if r['left_out'] else 'the whole part, nothing touches'}. Written to {out}")
    return 1 if job.wrong or r["left_out"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
