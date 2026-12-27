"""Cut a part out of its block, cutter by cutter, on a grid of 0.5 mm. What each cutter takes away, what stays standing, and about how long it takes.

Cutters and how deep they reach: JLCCNC's table (diameter: advised length). Roughing rate: CGS Tool's starting point for a 12.7 mm three-flute cutter in
aluminium (0.4 x 0.2 diameters, about 55 cm3/min), scaled with the diameter. Everything else is assumed and marked so: good for comparing two shapes, not for a quote. docs/mechanics.md shows that
halving or doubling the assumptions does not change which version wins."""
import math
import tomllib
from itertools import combinations, permutations
import numpy as np
from scipy import ndimage
import looked
import solids
from OCP.BRep import BRep_Tool
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.BRepGProp import BRepGProp
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.GProp import GProp_GProps
from OCP.TopAbs import TopAbs_REVERSED
from OCP.TopLoc import TopLoc_Location

G = 0.5
REACH = {4: 15, 6: 25, 10: 45, 20: 95}      # these four cut the whole arm as fast as with 3: 12, 8: 35, 12: 55 and 16: 75 beside them
RPM = 10000.0                       # (assumed) most of a small mill's spindle
RATE = {d: 55.0 * (d / 12.7) ** 3 * min(1.0, 10.0 / d if d > 12.7 else 1.0) for d in (3, *REACH)}     # cm3/min; above 12.7 mm the spindle turns slower
FEED = 1500.0                       # mm/min, finishing (assumed)
CHANGE, CLAMP = 8.0 / 60, 10.0      # min: a tool change with its approach; clamping, squaring up and finding zero (assumed)
PLATES = [6, 8, 10, 12, 15, 16, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 100, 110, 120, 130]      # mm, 6061 plate (assumed; seen on sale: most to 50)
DRILLED = 13.6                      # holes up to this are drilled
TAP = {2.05: "M2.5", 2.5: "M3", 3.3: "M4", 5.0: "M6", 5.2: "M5 insert"}
PIN = {2.0, 3.0, 4.0, 6.0, 8.0}
TURNED = ("base/base-post-1.step", "rack/holder-post.step", "rack/probe-post.step", "rack/thick-centring-plug.step", "rack/thin-centring-plug.step")
SAWN = ("rack/bench-strip.step",)            # off a flat bar, with two threads right through


def left_out(what, names, but=None):
    """A sentence for each metal part of the arm that is milled and not among `names`, the parts a check has looked at. `but`: {STEP file: why this check leaves it out}."""
    arm = tomllib.loads((solids.REPO / "arm" / "arm.toml").read_text(encoding="utf-8"))
    step = {p["name"]: p["step"] + ".step" for p in arm["part"] + arm["tool_part"]}
    left = looked.Looked(what, [s for s in looked.steps() if not s.startswith("skin/")], dict.fromkeys(TURNED, "turned, not milled") | dict.fromkeys(SAWN, "sawn and tapped, not milled") | (but or {}))
    left.at(*(step[n] for n in names))
    return left.missing()


def triangles(shape):
    """The part's skin as triangles, each turned so that its corners go round anticlockwise seen from outside."""
    BRepMesh_IncrementalMesh(shape, 0.05, False, 0.2, True)
    out = []
    for f in solids.faces(shape):
        loc = TopLoc_Location()
        t = BRep_Tool.Triangulation_s(f, loc)
        m = loc.Transformation()
        p = np.array([[q.X(), q.Y(), q.Z()] for q in (t.Node(i).Transformed(m) for i in range(1, t.NbNodes() + 1))])
        turn = -1 if f.Orientation() == TopAbs_REVERSED else 1
        out += [p[[i - 1 for i in t.Triangle(k).Get()][::turn]] for k in range(1, t.NbTriangles() + 1)]
    return np.array(out)


def voxels(shape, lo, n):
    """Metal or not at the middle of every cell: rays along z through a mesh of the part."""
    hits = [[] for _ in range(n[0] * n[1])]
    off = np.array([1.7e-4, 2.3e-4])                      # never exactly on an edge
    for t in triangles(shape):
        a, b, c = (t[:, :2] - lo[:2] - off) / G - .5
        i0, j0 = np.maximum(np.ceil(np.minimum(np.minimum(a, b), c)).astype(int), 0)
        i1, j1 = np.minimum(np.floor(np.maximum(np.maximum(a, b), c)).astype(int), np.array(n[:2]) - 1)
        det = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if i1 < i0 or j1 < j0 or abs(det) < 1e-12:
            continue
        i, j = np.meshgrid(np.arange(i0, i1 + 1), np.arange(j0, j1 + 1), indexing="ij")
        u = ((i - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (j - a[1])) / det
        v = ((b[0] - a[0]) * (j - a[1]) - (i - a[0]) * (b[1] - a[1])) / det
        ok = (u >= 0) & (v >= 0) & (u + v <= 1)
        z = t[0, 2] + u * (t[1, 2] - t[0, 2]) + v * (t[2, 2] - t[0, 2])
        for ii, jj, zz in zip(i[ok], j[ok], z[ok]):
            hits[ii * n[1] + jj].append(zz)
    grid, zc = np.zeros(n, bool), lo[2] + (np.arange(n[2]) + .5) * G
    for k, h in enumerate(hits):
        if h:
            h = sorted(h)
            for z0, z1 in zip(h[::2], h[1::2]):
                grid[k // n[1], k % n[1]] |= (zc > z0) & (zc < z1)
    return grid


def disc(r):
    k = int(r / G)
    y, x = np.mgrid[-k:k + 1, -k:k + 1]
    return np.hypot(x, y) * G <= r + 1e-9


def holes(shape):
    """Every round hole, its pieces joined: diameter, place, axis, depth."""
    whole = {}
    for h in solids.Probe(shape).rounds():
        k = (round(h["r"], 2), round(h["height"], 1), *np.round(h["at"], 1) + 0.0)
        whole.setdefault(k, h | {"turn": 0.0})["turn"] += h["turn"]
    return [h for h in whole.values() if h["turn"] > 3.2]


AXES = {"+x": (0, 1), "-x": (0, -1), "+y": (1, 1), "-y": (1, -1), "+z": (2, 1), "-z": (2, -1)}


def turned(grid, side):
    """The same cells, with `side` up."""
    k, s = AXES[side]
    g = np.moveaxis(grid, k, 2)
    return g[:, :, ::s]


class Job:
    def __init__(self, shape, skins=(), name="", plate=None):
        self.shape, self.name = shape, name
        g = GProp_GProps()
        BRepGProp.VolumeProperties_s(shape, g)
        self.volume = g.Mass()
        t = triangles(shape)
        self.lo, self.hi = t.reshape(-1, 3).min(0), t.reshape(-1, 3).max(0)
        size = self.hi - self.lo
        thin = int(np.argmin(size))
        self.skins = skins                                    # faces that stay as the plate was supplied
        need = size[thin] + {0: 2.0, 1: .5, 2: 0.0}[len(skins)]
        stock = size + 6.0
        stock[thin] = plate or next(p for p in PLATES if p >= need - 1e-6)
        self.stock, self.thin, self.size = stock, thin, size
        pad = 3
        self.n = tuple(int(math.ceil(s / G)) + 2 * pad for s in size)
        self.o = self.lo - pad * G
        self.part = voxels(shape, self.o, self.n)
        self.holes = [h for h in holes(shape) if 2 * h["r"] <= DRILLED]
        c = [self.o[k] + (np.arange(self.n[k]) + .5) * G for k in range(3)]
        for h in self.holes:                                 # holes are the drills' work: closed for the cutters
            a = h["axis"]
            k = int(np.argmax(np.abs(a)))
            i, j = [q for q in range(3) if q != k]
            r = np.hypot(c[i][:, None] - h["at"][i], c[j][None, :] - h["at"][j]) <= h["r"] + .8
            far = np.hypot(c[i][:, None] - h["at"][i], c[j][None, :] - h["at"][j])
            r, ring = far <= h["r"], (far > h["r"] + 1.4) & (far < h["r"] + 2.2)
            z = np.abs(c[k] - h["at"][k]) <= h["height"] / 2
            m = np.zeros(self.n, bool)
            v, part = np.moveaxis(m, k, 2), np.moveaxis(self.part, k, 2)
            for q in np.where(z)[0]:                         # where metal stands round most of it, or on a slope it would cast a shadow
                if part[:, :, q][ring].mean() > .6:
                    v[:, :, q][r] = True
            for q in np.where(~z & (np.abs(c[k] - h["at"][k]) <= h["height"] / 2 + 1.2))[0]:     # the bevel at its mouth, only where there is metal round it
                if part[:, :, q][ring].mean() > .5:
                    v[:, :, q][far <= h["r"] + 1.2] = True
            inside = np.ones(self.n, bool)
            for q in range(3):
                s = [None] * 3
                s[q] = slice(None)
                inside &= ((c[q] > self.lo[q]) & (c[q] < self.hi[q]))[tuple(s)]
            self.part |= m & inside
        self.maps = {}

    def reach(self, side, d):
        """How deep this cutter leaves the metal everywhere, coming from `side` (height above the grid's floor, mm)."""
        if (side, d) not in self.maps:
            p = turned(self.part, side)
            top = np.where(p.any(2), p.shape[2] - np.argmax(p[:, :, ::-1], axis=2), 0) * G
            r, clean = d / 2, top
            wide = int(math.ceil((r + 1) / G / 4)) * 4         # room for the cutter to run round the outside
            top = np.pad(top, wide)
            tip = ndimage.grey_dilation(top, footprint=disc(r - .2), mode="constant", cval=0.0)
            q = 4                                               # the holder, 10 mm wider all round, on a coarser grid
            coarse = top[:top.shape[0] // q * q, :top.shape[1] // q * q].reshape(top.shape[0] // q, q, -1, q).max((1, 3))
            k = int((r + 10) / (G * q))
            y, x = np.mgrid[-k:k + 1, -k:k + 1]
            held = ndimage.grey_dilation(coarse, footprint=np.hypot(x, y) <= k, mode="constant", cval=0.0) - REACH[d]
            held = np.pad(np.kron(held, np.ones((q, q))), ((0, top.shape[0] % q), (0, top.shape[1] % q)), mode="edge")
            tip = np.maximum(tip, held)
            left = ndimage.grey_erosion(tip, footprint=disc(r - .2), mode="nearest")[wide:-wide, wide:-wide]
            top = clean
            self.maps[side, d] = (np.maximum(left, top), top)
        return self.maps[side, d]

    def drills(self, sides):
        """The holes each side gets: from the first that sees both the hole's mouth and its floor."""
        probe, out = solids.Probe(self.shape), {s: [] for s in sides}
        for h in self.holes:
            for s in sides:
                k, sg = AXES[s]
                a = np.zeros(3)
                a[k] = sg
                if abs(h["axis"] @ a) > .99 and probe.free(h["at"] + a * .01, a):
                    out[s].append(h)
                    break
        return out

    def cut(self, sides, pick=None, grip=True):
        """Cut it from these sides, in this order. Returns what every step does."""
        stock = np.ones(self.n, bool)
        for side in self.skins:
            k, sg = AXES[side]
            c = self.o[k] + (np.arange(self.n[k]) + .5) * G
            np.moveaxis(stock, k, 0)[(c > self.hi[k]) if sg > 0 else (c < self.lo[k])] = False
        extra = max(0.0, float(np.prod(self.stock)) - stock.sum() * G ** 3)     # round the grid: all taken in the first clamping
        steps, drilled = [], self.drills(sides)
        for number, side in enumerate(sides):
            s, p = turned(stock, side), turned(self.part, side)
            high = np.concatenate([np.zeros((*s.shape[:2], 1)), np.cumsum(s, axis=2)], 2) * G ** 3
            total = high[:, :, -1]
            above = lambda m: (total - np.take_along_axis(high, np.round(m / G).astype(int)[:, :, None], 2)[:, :, 0]).sum()
            can = {d: self.reach(side, d)[0] for d in REACH}
            best_map = np.minimum.reduce(list(can.values()))
            most = above(best_map)
            best = None
            for count in (1, 2, 3):
                for chosen in combinations(sorted(REACH, reverse=True), count):
                    m, done, minutes, took = None, 0.0, 0.0, []
                    for d in chosen:
                        m = can[d] if m is None else np.minimum(m, can[d])
                        v = above(m) - done
                        if d == chosen[0] and number == 0:
                            v += extra
                        deep = min(REACH[d], float(p.shape[2] * G))
                        slow = min(1.0, 3.5 * d / deep)
                        minutes += v / 1000 / (RATE[d] * slow) + CHANGE
                        took.append((d, v / 1000))
                        done += v - (extra if d == chosen[0] and number == 0 else 0)
                    minutes += (most - done) / 1000 / RATE[3] * 3       # what stays standing has to go some day, with the finest one
                    if best is None or minutes < best[0]:
                        best = (minutes, took, m)
            rough, took, m = best
            new = np.arange(s.shape[2])[None, None, :] * G >= m[:, :, None] - 1e-6
            fresh = s & new
            # finishing: floors and walls that this clamping laid bare
            top = self.reach(side, min(REACH))[1]
            bare = fresh.any(2) & (np.abs(m - top) < G / 2) & (top > 0)
            fine = min(d for d, v in took)
            wide = max(fine, 6)
            floor = bare.sum() * G * G
            low = np.where(fresh.any(2), m, np.inf)
            wall = 0.0
            for ax in (0, 1):
                a, b = low, np.roll(m, 1, ax)
                wall += np.where(np.isfinite(a), np.maximum(b - a, 0), 0)[1:-1, 1:-1].sum() * G
                b = np.roll(m, -1, ax)
                wall += np.where(np.isfinite(a), np.maximum(b - a, 0), 0)[1:-1, 1:-1].sum() * G
            wall *= math.pi / 4                                  # a staircase of cells is longer than the curve it stands for
            finish = floor / (.6 * wide * FEED) + wall / (1.0 * fine * FEED)
            stock_side = turned(stock, side)
            stock_side &= ~new
            h = drilled[side]
            steps.append(dict(side=side, mills=took, rough=rough, floor=floor, wall=wall, finish=finish, holes=h, **self.drilling(h)))
        self.standing = stock & ~self.part
        left = (stock & ~self.part).sum() * G ** 3
        gouge = (self.part & ~stock).sum() * G ** 3
        slope = self.slopes()
        return dict(steps=steps, left=left, gouge=gouge, slope=slope[0], slope_min=slope[1], undrilled=len(self.holes) - sum(len(v) for v in drilled.values()))

    def lumps(self, least):
        """What cut() left standing, in connected pieces of at least so many mm³: (mm³, the cells' middles)."""
        found, count = ndimage.label(self.standing, np.ones((3, 3, 3)))
        cells = [np.argwhere(found == i) for i in range(1, count + 1)] if count < 400 else []
        return [(len(c) * G ** 3, self.o + (c + .5) * G) for c in cells if len(c) * G ** 3 >= least]

    def slopes(self):
        """Faces that lie across every cutter, larger than a bevel: a ball cutter goes over them in lines 0.4 mm apart."""
        area, bevels = 0.0, 0.0
        for f in solids.faces(self.shape):
            s = BRepAdaptor_Surface(f)
            if not str(s.GetType()).endswith("Plane"):
                continue
            n = s.Plane().Axis().Direction()
            if max(abs(n.X()), abs(n.Y()), abs(n.Z())) > .999:
                continue
            if sorted((abs(n.X()), abs(n.Y()), abs(n.Z())))[0] < 1e-3:
                g = GProp_GProps()
                BRepGProp.SurfaceProperties_s(f, g)
                (area, bevels) = (area + g.Mass(), bevels) if g.Mass() > 120 else (area, bevels + g.Mass())
        return area, area / (.4 * 2000.0)

    def drilling(self, hs):
        """Tools and minutes for the holes of one clamping. Counterbores are milled round."""
        tools, minutes, kinds = set(), 0.0, {}
        for h in hs:
            d, deep = round(2 * h["r"], 2), h["height"]
            inner = any(o is not h and o["r"] < h["r"] - .1 and np.linalg.norm(np.cross(o["at"] - h["at"], h["axis"])) < .05 for o in self.holes)
            if inner and d >= 4.4:
                tools.add("mill 4" if d < 8 else "mill 6")
                minutes += (4 + 10) / 60
                kinds[f"seat Ø{d:g}"] = kinds.get(f"seat Ø{d:g}", 0) + 1
                continue
            name = TAP.get(d)
            tools |= {"spot", f"drill {d:g}"}
            minutes += (3 + 3 + deep / 8.0) / 60                # spot; drill at 8 mm/s with its way there (assumed)
            if name:
                tools.add(f"tap {name}")
                minutes += (4 + deep / 5.0) / 60
                kinds[name] = kinds.get(name, 0) + 1
            elif d in PIN:
                tools.add(f"ream {d:g}")
                minutes += (4 + deep / 4.0) / 60
                kinds[f"pin Ø{d:g}"] = kinds.get(f"pin Ø{d:g}", 0) + 1
            else:
                kinds[f"Ø{d:g}"] = kinds.get(f"Ø{d:g}", 0) + 1
        return dict(hole_tools=tools, hole_min=minutes + CHANGE * len(tools), kinds=kinds)


def fits(shape):
    """Round seats that have to be right to a few hundredths: a joint's ring, the rims on its output."""
    want = {90.0: "J1/J2 ring", 80.0: "J3 ring", 70.0: "wrist ring", 31.5: "ISO recess"}
    found = set()
    for h in solids.Probe(shape).rounds():
        d = round(2 * h["r"], 1)
        if d in want or d == 60.0:
            found.add((d, tuple(np.round(h["at"], 0))))
    return len(found)


def total(job, sides):
    r = job.cut(sides)
    mills = {f"mill {d}" for s in r["steps"] for d, _ in s["mills"]}
    tools = mills | {t for s in r["steps"] for t in s["hole_tools"]} | {"bevel"} | ({"ball 6"} if r["slope"] else set())
    r["tools"] = tools
    r["cutting"] = sum(s["rough"] + s["finish"] + s["hole_min"] for s in r["steps"]) + r["slope_min"] + 2.0 * (r_fits := fits(job.shape)) + .5 * len(r["steps"])
    r["fits"], r["clampings"] = r_fits, len(sides)
    r["stock_kg"], r["part_kg"] = float(np.prod(job.stock)) * 2.7e-6, job.volume * 2.7e-6
    return r

