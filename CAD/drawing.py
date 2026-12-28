"""The shop drawing of a made part: one A3 sheet as PDF, with the same name as the part's STEP file, in docs/drawings.

  python CAD/drawing.py                   every part of CAD/drawings.toml
  python CAD/drawing.py "tool plate"      one part: its PDF, its picture and the first page there, README.md
  python CAD/drawing.py current           holds each part against its drawing's words, and tells which drawing is older than its part, its words or its tolerances

The shape is the STEP file's. The sheet says what the shop has to hit: each size is measured on the part, never typed, and each tolerance has to stand in
docs/accuracy.md. It stops where the part and the words no longer agree: a place that is gone, one more hole of a kind, or a face that no word names.
What it cannot tell is whether a tolerance is missing. So a second reader goes over each sheet, and CAD/drawings.toml notes which version they read (`read`): the sheet
says so only as long as nothing on it has changed since.
"""

from __future__ import annotations

import hashlib
import io
import json
import math
import re
import sys
import tomllib

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import PathPatch
from matplotlib.path import Path
from OCP.BRep import BRep_Tool
from OCP.BRepAdaptor import BRepAdaptor_Curve, BRepAdaptor_Surface
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepLib import BRepLib
from OCP.Bnd import Bnd_Box
from OCP.BRepTools import BRepTools_WireExplorer
from OCP.GCPnts import GCPnts_TangentialDeflection
from OCP.GeomAbs import GeomAbs_SurfaceType as KIND
from OCP.gp import gp_Ax2
from OCP.HLRAlgo import HLRAlgo_Projector
from OCP.HLRBRep import HLRBRep_Algo, HLRBRep_HLRToShape
from OCP.TopAbs import TopAbs_EDGE, TopAbs_REVERSED, TopAbs_WIRE
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS

import cam
import sheet
import solids

DOCS = solids.REPO / "docs" / "drawings"
MADE = DOCS / "made.json"        # of each drawing: the part, and what it was made from
A3 = (420.0, 297.0)
THICK, THIN = .5, .22           # mm, the lines
DARK, GREY, OPEN = "#111418", "#6b727d", "#0b57d0"
HIT = .006                      # mm: a size on the part is the one that is meant
plt.rcParams["pdf.fonttype"] = 42
plt.rcParams["hatch.linewidth"] = .35


# ------------------------------------------------------------------ the part, as the sheet sees it

class Part:
    """The drawn part in the sheet's own frame: x to the right, y up, depth away from the eye, all from the middle bore and the face nearest the eye."""

    def __init__(self, job):
        self.job, self.file = job, cam.step_file(job["name"])
        self.shape = solids.step(self.file)
        self.away, self.y = cam.unit(job["look"]), cam.unit(job["up"])
        self.x = np.cross(self.away, self.y)
        self.zero = np.zeros(3)
        self.faces = [self.read(f) for f in solids.faces(self.shape)]
        middle = [f for f in self.faces if f["kind"] == "round" and f["hollow"] and abs(2 * f["r"] - job["middle"]) < HIT]
        if not middle:
            raise SystemExit(f"{job['name']}: no bore Ø{job['middle']} to count from")
        near = min(f["low"] for f in self.faces)
        self.zero = middle[0]["at"][0] * self.x + middle[0]["at"][1] * self.y + near * self.away
        self.faces = [self.read(f) for f in solids.faces(self.shape)]
        self.thick = max(f["high"] for f in self.faces)
        self.named = set()

    def flat(self, p):
        p = np.asarray(p, float) - self.zero
        return np.array([p @ self.x, p @ self.y, p @ self.away])

    def read(self, face):
        a, b = BRepAdaptor_Surface(face), Bnd_Box()
        BRepBndLib.AddOptimal_s(face, b, False, False)
        lo, hi = b.CornerMin(), b.CornerMax()
        ends = [self.flat(p) for p in [(lo.X(), lo.Y(), lo.Z()), (hi.X(), hi.Y(), hi.Z())]]
        out = dict(low=min(e[2] for e in ends), high=max(e[2] for e in ends))
        kind, xyz = a.GetType(), lambda v: np.array([v.X(), v.Y(), v.Z()])
        if kind == KIND.GeomAbs_Plane:
            n, p = xyz(a.Plane().Axis().Direction()), self.flat(xyz(a.Plane().Location()))
            n = np.array([n @ self.x, n @ self.y, n @ self.away])
            return out | (dict(kind="floor", deep=p[2]) if abs(n[2]) > .999 else dict(kind="wall", n=n[:2], c=float(n[:2] @ p[:2])))
        if kind in (KIND.GeomAbs_Cylinder, KIND.GeomAbs_Cone):
            q = a.Cylinder() if kind == KIND.GeomAbs_Cylinder else a.Cone()
            if abs(xyz(q.Axis().Direction()) @ self.away) < .999:
                return out | dict(kind="other")
            out |= dict(at=self.flat(xyz(q.Axis().Location()))[:2], hollow=(face.Orientation() == TopAbs_REVERSED) == q.Position().Direct())
            if kind == KIND.GeomAbs_Cylinder:
                return out | dict(kind="round", r=q.Radius())
            half = abs(q.SemiAngle())
            tip = self.flat(xyz(q.Apex()))[2]
            return out | dict(kind="cone", half=math.degrees(half), tip=tip, end=2 * abs(tip - out["high"]) * math.tan(half))
        return out | dict(kind="other")

    def take(self, what, test, count=None):
        """The faces that fit, now named on the sheet."""
        got = [i for i, f in enumerate(self.faces) if test(f)]
        if not got or (count and len(got) != count):
            raise SystemExit(f"{self.job['name']}: {what}: {len(got)} on the part, {count or 'some'} meant in CAD/drawings.toml")
        self.named |= set(got)
        return [self.faces[i] for i in got]

    def spots(self, found):
        """Where these stand, each once, clockwise from up."""
        out = {}
        for f in found:
            out.setdefault(tuple(np.round(f["at"], 2) + 0.0), f["at"])
        return sorted(out.values(), key=lambda p: angle(p))

    def lines(self, shape, eye, right, smooth=False):
        """What an eye in this direction sees of a shape: its lines without the hidden ones, as points in the picture's own x and y."""
        algo = HLRBRep_Algo()
        algo.Add(shape)
        algo.Projector(HLRAlgo_Projector(gp_Ax2(solids.pnt(self.zero), solids.direction(eye), solids.direction(right))))
        algo.Update()
        algo.Hide()
        seen, out = HLRBRep_HLRToShape(algo), []
        for part in [seen.VCompound(), seen.OutLineVCompound(), *([seen.Rg1LineVCompound()] if smooth else [])]:
            if part is None or part.IsNull():
                continue
            BRepLib.BuildCurves3d_s(part)
            e = TopExp_Explorer(part, TopAbs_EDGE)
            while e.More():
                out.append(points(TopoDS.Edge(e.Current()))[:, :2])
                e.Next()
        return out


def points(edge):
    c = BRepAdaptor_Curve(edge)
    d = GCPnts_TangentialDeflection(c, .05, .01)
    out = np.array([[p.X(), p.Y(), p.Z()] for p in (d.Value(i) for i in range(1, d.NbPoints() + 1))])
    return out[::-1] if edge.Orientation() == TopAbs_REVERSED else out


def angle(p):
    """Degrees from up, clockwise."""
    return math.degrees(math.atan2(p[0], p[1])) % 360


def out_at(degrees, r):
    return r * np.array([math.sin(math.radians(degrees)), math.cos(math.radians(degrees))])


def is_(a, b):
    return abs(a - b) < HIT


def number(v, places=2):
    return f"{v:.{places}f}".rstrip("0").rstrip(".") if places else f"{v:.0f}"


# ------------------------------------------------------------------ what the sheet says

def tolerance(job, what, text, row):
    """A tolerance has to stand in docs/accuracy.md, in the row it is taken from."""
    for line in (solids.REPO / "docs" / "accuracy.md").read_text(encoding="utf-8").splitlines():
        if line.startswith(f"| {row} |"):
            if re.search(re.escape(text.replace(" ", "")) + r"(?![\d.]*\d)", line.replace(" ", "")):
                return text
            raise SystemExit(f"{job['name']}: {what} asks {text}, and the row \"{row}\" of docs/accuracy.md does not")
    raise SystemExit(f"{job['name']}: docs/accuracy.md has no row \"{row}\"")


def jobs():
    return tomllib.loads((solids.REPO / "CAD" / "drawings.toml").read_text(encoding="utf-8"))


def mark(name):
    """What a sheet is made from, as twelve letters: the part, the words, and the rows of docs/accuracy.md that they name. Not who has read it."""
    job = {k: v for k, v in jobs()[cam.slug(name)].items() if k != "read"}
    rows = {v for k, v in walk(job) if k.endswith("row")}
    table_ = [line for line in (solids.REPO / "docs" / "accuracy.md").read_text(encoding="utf-8").splitlines() if any(line.startswith(f"| {r} |") for r in rows)]
    return hashlib.sha256(cam.step_file(name).read_bytes() + json.dumps([job, table_], sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:12]


def walk(it):
    for k, v in it.items() if isinstance(it, dict) else ():
        for w in v if isinstance(v, list) else [v]:
            yield from walk(w) if isinstance(w, dict) else [(k, w)]


def was_read(name):
    """The day a second reader found this very version right, or None."""
    read = jobs()[cam.slug(name)].get("read")
    return read["on"] if read and read["of"] == mark(name) else None


def described(name):
    """The part with all that its sheet says of it, measured. Stops where part and words do not agree."""
    job = jobs()[cam.slug(name)]
    part, said = Part(job), dict(rows=[], size={}, ask={}, open=[])
    part.take("the back face", lambda f: f["kind"] == "floor" and is_(f["deep"], 0))
    part.take("the front face", lambda f: f["kind"] == "floor" and is_(f["deep"], part.thick))
    lobes = part.spots([f for f in part.faces if f["kind"] == "round" and not f["hollow"] and any(is_(f["r"], l["r"]) for l in job.get("lobe", []))])
    for h in job["hole"]:
        found = part.take(f"hole {h['mark']}", lambda f: f["kind"] == "round" and f["hollow"] and is_(2 * f["r"], h["d"]))
        spots = part.spots(found)
        if len(spots) != h["count"]:
            raise SystemExit(f"{job['name']}: {len(spots)} holes Ø{h['d']} on the part, {h['count']} meant at {h['mark']}")
        here = lambda f, p: "at" in f and np.linalg.norm(f["at"] - p) < HIT
        cones, words = [f for p in spots for f in part.faces if f["kind"] == "cone" and here(f, p)], {}
        if cones:
            part.take(f"cone at {h['mark']}", lambda f: f["kind"] == "cone" and any(here(f, p) for p in spots), h["count"])
            words["end"] = number(cones[0]["end"], 1)
        if "ball" in h:                 # it touches the cone on a circle: so deep its middle lies
            middle = cones[0]["tip"] - h["ball"] / 2 / math.sin(math.radians(cones[0]["half"]))
            said["ball"] = dict(d=h["ball"], middle=middle, below=middle - h["ball"] / 2, past=middle + h["ball"] / 2 - part.thick, cone=2 * cones[0]["half"],
                                ask=tolerance(job, "the ball's height", h["ball_ask"], h["ball_row"]))
        deep = [None] * len(spots)
        if "pocket" in h:
            part.take(f"pocket at {h['mark']}", lambda f: f["kind"] == "round" and f["hollow"] and is_(2 * f["r"], h["pocket"]) and any(here(f, p) for p in spots), h["count"])
            part.take(f"pocket walls at {h['mark']}", lambda f: f["kind"] == "wall" and any(is_(abs(f["n"] @ p - f["c"]), h["pocket"] / 2) for p in spots))
            deep = [next(f["high"] for f in part.faces if f["kind"] == "round" and is_(2 * f["r"], h["pocket"]) and here(f, p)) for p in spots]
            part.take(f"pocket floors at {h['mark']}", lambda f: f["kind"] == "floor" and any(is_(f["deep"], d) for d in deep))
        place = tolerance(job, h["mark"], h["place"], h["row"]) if "place" in h else None
        said["rows"] += [dict(mark=f"{h['mark']}{i + 1}" if h["count"] > 1 else h["mark"], at=p, r=h["d"] / 2, hole=h, place=place,
                              says=h["says"].format(**words, deep=number(d, 1) if d else "")) for i, (p, d) in enumerate(zip(spots, deep))]
    for l in job.get("lobe", []):
        part.take("lobes", lambda f: f["kind"] == "round" and not f["hollow"] and is_(f["r"], l["r"]), l["count"])
        bare = [p for p in lobes if all(np.linalg.norm(p - r["at"]) > .1 for r in said["rows"])]
        said["rows"] += [dict(mark=f"{l['mark']}{i + 1}" if len(bare) > 1 else l["mark"], at=p, r=0, hole=l, place=None, says=l["says"]) for i, p in enumerate(bare)]
        said["lobes"] = dict(r=l["r"], count=l["count"], over=2 * max(np.linalg.norm(p) for p in lobes) + 2 * l["r"])
    for s in job["size"]:
        at_middle = lambda f: np.linalg.norm(f["at"]) < HIT
        if "d" in s:
            part.take(s["what"], lambda f: f["kind"] == "round" and is_(2 * f["r"], s["d"]) and at_middle(f))
        if "floor" in s:
            part.take(s["what"], lambda f: f["kind"] == "floor" and is_(f["deep"], s["floor"]))
        if "wall" in s:
            s["count"] = len(part.take(s["what"], lambda f: f["kind"] == "wall" and is_(abs(f["c"]), s["wall"])))
        if "wide" in s:
            part.take(s["what"], lambda f: f["kind"] == "wall" and is_(abs(f["c"]), s["wide"] / 2))
        for r in s.get("corners", []):
            part.take(f"{s['what']}, corners", lambda f: f["kind"] == "round" and is_(f["r"], r))
        said["size"][s["what"]] = s
    for a in [*job["ask"], *(s for s in job["size"] if "ask" in s)]:
        said["ask"][a["what"]] = a["ask"]
        if not a.get("open"):
            tolerance(job, a["what"], f"Ø{number(a['d'])} {a['ask']}" if "d" in a else a["ask"], a["row"])
        if a.get("open"):
            said["open"].append(a["what"])
    left = [f for i, f in enumerate(part.faces) if i not in part.named]
    if left:
        f = left[0]
        where = f", {f['at'][0]:.2f} right and {f['at'][1]:.2f} up" if "at" in f else ""
        raise SystemExit(f"{job['name']}: {len(left)} faces that no word of CAD/drawings.toml names, the first a {f['kind']} {f['low']:.2f} to {f['high']:.2f} deep"
                         f"{', Ø' + number(2 * f['r']) if 'r' in f else ''}{where}")
    return part, said


# ------------------------------------------------------------------ the sheet

class Sheet(sheet.Page):
    """An A3 sheet measured in mm from its upper left corner."""

    def __init__(self):
        self.figure = plt.figure(figsize=(A3[0] / 25.4, A3[1] / 25.4), dpi=200)         # as it is saved: words are as wide as measured
        self.axes = self.figure.add_axes([0, 0, 1, 1])
        self.axes.set(xlim=(0, A3[0]), ylim=(A3[1], 0))
        self.axes.axis("off")
        self.pen = self.figure.canvas.get_renderer()

    def line(self, *points, wide=THIN, colour=DARK, dash=None, over=4):
        p = np.array(points, float)
        self.axes.plot(p[:, 0], p[:, 1], color=colour, lw=wide / 25.4 * 72, zorder=over, solid_capstyle="round", solid_joinstyle="round", dash_capstyle="butt",
                       **(dict(linestyle=(0, [v / wide for v in dash])) if dash else {}))

    def arrow(self, tip, tail, colour=DARK, long=2.6):
        tip, tail = np.array(tip, float), np.array(tail, float)
        u = (tail - tip) / np.linalg.norm(tail - tip)
        v = np.array([-u[1], u[0]])
        self.axes.add_patch(plt.Polygon([tip, tip + long * u + .42 * v, tip + long * u - .42 * v], color=colour, lw=0, zorder=4))

    def words(self, x, y, text, size=8, across="left", up="center", colour=DARK, turn=0, weight="normal", clear=False):
        self.axes.text(x, y, text, fontsize=size, ha=across, va=up, color=colour, rotation=turn, rotation_mode="anchor", fontweight=weight, zorder=6,
                       **(dict(bbox=dict(boxstyle="square,pad=0.12", fc="white", ec="none")) if clear else {}))

    def across(self, x0, x1, y, text, reach=(None, None), colour=DARK, beside=False):
        """A size from x0 to x1, its line at height y; `reach`: where its two help lines begin."""
        for x, r in zip((x0, x1), reach):
            if r is not None:
                self.line((x, r), (x, y + math.copysign(1.4, y - r)), colour=colour)
        if x1 - x0 > 9:
            self.line((x0, y), (x1, y), colour=colour)
            self.arrow((x0, y), (x1, y), colour), self.arrow((x1, y), (x0, y), colour)
        else:
            self.line((x0 - 5, y), (x1 + 5, y), colour=colour)
            self.arrow((x0, y), (x0 - 5, y), colour), self.arrow((x1, y), (x1 + 5, y), colour)
        if beside:
            self.words(x1 + 6, y, text, colour=colour)
        else:
            self.words((x0 + x1) / 2, y - .7, text, across="center", up="bottom", colour=colour, clear=True)

    def down(self, y0, y1, x, text, reach=(None, None), colour=DARK, left=False):
        """A size from y0 down to y1, its line at x, its words beside it."""
        for y, r in zip((y0, y1), reach):
            if r is not None:
                self.line((r, y), (x + math.copysign(1.4, x - r), y), colour=colour)
        if y1 - y0 > 7:
            self.line((x, y0), (x, y1), colour=colour)
            self.arrow((x, y0), (x, y1), colour), self.arrow((x, y1), (x, y0), colour)
        else:
            self.line((x, y0 - 4.5), (x, y1 + 4.5), colour=colour)
            self.arrow((x, y0), (x, y0 - 4.5), colour), self.arrow((x, y1), (x, y1 + 4.5), colour)
        self.words(x + (-1.2 if left else 1.2), (y0 + y1) / 2, text, across="right" if left else "left", colour=colour, clear=True)

    def leader(self, tip, *way, text, size=8, left=False, colour=DARK):
        """Words with a line to the place they speak of. The last point of `way` is where the words stand."""
        self.line(tip, *way, colour=colour)
        self.arrow(tip, way[0], colour)
        x, y = way[-1]
        for k, row in enumerate(text.split("\n")):
            self.words(x + (-1 if left else 1), y + 3.9 * k, row, size, across="right" if left else "left", colour=colour)

    def frame(self, x, y, cells, size=8, colour=DARK):
        """A tolerance frame, its left edge at x, its middle at y. Returns its right edge."""
        for c in cells:
            w = 6.5 if c == "place" else max(self.wide(c, size) + 2.4, 6)
            self.axes.add_patch(plt.Rectangle((x, y - 2.8), w, 5.6, fc="white", ec=colour, lw=THIN / 25.4 * 72, zorder=5))
            if c == "place":            # its sign, which the font does not have
                self.line(*[(x + w / 2 + 1.25 * math.cos(t), y + 1.25 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 40)], colour=colour, over=6)
                self.line((x + w / 2 - 2, y), (x + w / 2 + 2, y), colour=colour, over=6), self.line((x + w / 2, y - 2), (x + w / 2, y + 2), colour=colour, over=6)
            else:
                self.words(x + w / 2, y, c, size, across="center", colour=colour)
            x += w
        return x


def section(part, degrees):
    """The part cut through the middle at this angle: what stands in the cut, and the lines seen behind it. x along the cut, y the depth."""
    along = out_at(degrees, 1.0)
    along = along[0] * part.x + along[1] * part.y
    eye = np.cross(along, -part.away)
    big = 400.0
    half = solids.cut(part.shape, solids.block(part.zero + eye * big / 2, np.column_stack([along, np.cross(eye, along), eye]), (big, big, big)))
    see = lambda q: np.column_stack([(q - part.zero) @ along, (q - part.zero) @ part.away])
    pieces = []
    for f in solids.faces(half):
        a = BRepAdaptor_Surface(f)
        if a.GetType() != KIND.GeomAbs_Plane:
            continue
        n, p = a.Plane().Axis().Direction(), a.Plane().Location()
        if abs(abs(np.array([n.X(), n.Y(), n.Z()]) @ eye) - 1) > 1e-6 or abs((np.array([p.X(), p.Y(), p.Z()]) - part.zero) @ eye) > 1e-4:
            continue
        rings, e = [], TopExp_Explorer(f, TopAbs_WIRE)
        while e.More():
            w, ring = BRepTools_WireExplorer(TopoDS.Wire(e.Current())), []
            while w.More():
                ring.append(see(points(w.Current())))
                w.Next()
            rings.append(np.vstack(ring))
            e.Next()
        pieces.append(rings)
    behind = [np.column_stack([l[:, 0], -l[:, 1]]) for l in part.lines(half, eye, along)]
    return pieces, behind


def hatch(s, rings, to):
    codes, all_ = [], []
    for ring in rings:
        q = np.array([to(p) for p in ring])
        all_.append(np.vstack([q, q[:1]]))
        codes += [Path.MOVETO] + [Path.LINETO] * (len(q) - 1) + [Path.CLOSEPOLY]
    s.axes.add_patch(PathPatch(Path(np.vstack(all_), codes), fc="white", ec=DARK, lw=THICK / 25.4 * 72, hatch="////", zorder=3))


def main_view(s, part, said, at, k):
    job, to = part.job, lambda p: np.array([at[0] + k * p[0], at[1] - k * p[1]])
    for l in part.lines(part.shape, -part.away, part.x):
        s.line(*[to(p) for p in l], wide=THICK, over=2)
    edge = said["lobes"]["over"] / 2
    s.line(*[to(out_at(t, edge)) for t in np.linspace(0, 360, 181)], colour=GREY, dash=(3, 1))
    s.line(*[to(out_at(t, 34.0)) for t in np.linspace(0, 360, 181)], colour=GREY, dash=(5, .8, .8, .8))
    for a, b in [((-edge - 3, 0), (edge + 3, 0)), ((0, -edge - 3), (0, edge + 3))]:
        s.line(to(a), to(b), colour=GREY, dash=(5, .8, .8, .8))
    for row in said["rows"]:
        p, r = row["at"], max(row["r"], 1.2)
        s.line(to(p - [r + 1, 0]), to(p + [r + 1, 0])), s.line(to(p - [0, r + 1]), to(p + [0, r + 1]))
        labels, hole = row["hole"].get("labels"), row["hole"]
        if thread := re.match(r"M(\d+)", row["says"]):              # three quarters of a circle, as wide as the thread
            s.line(*[to(p + out_at(t, int(thread[1]) / 2)) for t in np.linspace(-80, 170, 60)])
        if hole.get("inside"):
            q = out_at(angle(p), 10.0)
            s.line(to(out_at(angle(p), 12.6)), to(p * (1 - r / np.linalg.norm(p))))
        elif labels:
            q = out_at(labels[int(row["mark"][1:]) - 1], edge + 5)
            s.line(to(q * (edge + 2) / (edge + 5)), to(p + r * (q - p) / np.linalg.norm(q - p)))
        else:
            q = out_at(angle(p), edge + 5)
        s.words(*to(q), row["mark"], 10, across="center", weight="bold")
    for name, t in job["sections"]:
        for side in (0, 180):
            q, u = out_at(t + side, edge + 1.5), out_at(t + side, 1.0)
            s.line(to(q), to(q + 7 * u), wide=.7)
            tip, eye = q + 5.5 * u, out_at(t - 90, 1.0)
            s.line(to(tip), to(tip + 5 * eye)), s.arrow(to(tip + 5 * eye), to(tip))
            s.words(*to(tip + 1.6 * u + 6.2 * eye), name, 10, across="center", weight="bold")
    return to


def draw(name):
    part, said = described(name)
    job, size, ask, s, k = part.job, said["size"], said["ask"], Sheet(), 2.0
    tone = lambda what: OPEN if what in said["open"] else DARK
    s.axes.add_patch(plt.Rectangle((7, 7), A3[0] - 14, A3[1] - 14, fc="none", ec=DARK, lw=THICK / 25.4 * 72))

    # the view from the back
    at = (110.0, 108.0)
    to = main_view(s, part, said, at, k)
    lobe, slot, pocket, outline = said["lobes"], size["slot"], size["pocket"], size["outline"]
    s.leader(to(out_at(322, lobe["over"] / 2)), (54, 14), (52, 14), text=f"Ø{number(lobe['over'], 1)} {ask['lobes']}\nover the lobes' ends", left=True)
    rest = next(r["at"] for r in said["rows"] if r["mark"].startswith("G"))
    s.leader(to(rest + out_at(20, lobe["r"])), (150, 16), (152, 16), text=f"{lobe['count']} lobes R{number(lobe['r'], 1)}, on B, C, F and G;\nbetween them Ø{number(outline['d'], 1)}, run in with R{number(outline['corners'][0], 1)},\nbeside G R{number(outline['corners'][1], 1)}")
    s.leader(to(out_at(204.5, 32.0)), (78, 197), (76, 197), text=f"{pocket['count']} pockets round B, {number(pocket['floor'], 1)} deep, corners R{number(pocket['corners'][0], 1)},\nfrom {number(pocket['wall'], 1)} off the middle out over the rim", left=True)
    s.down(to((0, slot["wide"] / 2))[1], to((0, -slot["wide"] / 2))[1], 22, f"{number(slot['wide'], 1)}", reach=(to((-29.6, 0))[0], to((-28.4, 0))[0]), left=True)
    s.words(at[0], 208.5, "From the back, 2:1", 9, across="center", weight="bold")

    # the two cuts
    x, wide = 312.0, said["lobes"]["over"] / 2
    for n, (letter, degrees) in enumerate(job["sections"]):
        y = 34.0 + 51 * n
        pieces, behind = section(part, degrees)
        cut = lambda p, y=y: np.array([x + k * p[0], y + k * p[1]])
        for l in behind:
            s.line(*[cut(p) for p in l], over=2)
        for rings in pieces:
            hatch(s, rings, cut)
        s.line(cut((0, -3)), cut((0, part.thick + 3)), colour=GREY, dash=(5, .8, .8, .8))
        s.words(x, y - 18, f"{letter}–{letter}, 2:1", 9, across="center", weight="bold")
        top, low = y, y + k * part.thick
        if n == 0:
            s.across(x - size["bore"]["d"], x + size["bore"]["d"], low + 8, f"Ø{number(size['bore']['d'], 1)} {ask['bore']}", (low, low), tone("bore"))
            s.across(x - size["ledge"]["d"], x + size["ledge"]["d"], y - 8, f"Ø{number(size['ledge']['d'], 1)} {ask['ledge']}", (y, y), tone("ledge"))
            s.down(top, y + k * size["slot"]["floor"], x - 2 * 29 - 8, number(size["slot"]["floor"], 1), (x - 2 * 20, x - 2 * 29), left=True)
            s.down(top, low, x + k * wide + 7, number(part.thick, 1), (x + 2 * 39, x + 2 * 39))
            s.down(top, y + k * size["ledge"]["floor"], x + 2 * 15.75 - 9, number(size["ledge"]["floor"], 1), (x + 2 * 15.75, x + 2 * 15.75), left=True)
            s.frame(x + 47, y - 11, ["⏥", ask["flat"]], colour=tone("flat"))
            s.line((x + 53, y - 8.2), (x + 53, y), colour=tone("flat")), s.arrow((x + 53, y), (x + 53, y - 8), tone("flat"))
            s.axes.add_patch(plt.Polygon([(x + 82.5, y), (x + 80.9, y - 2.8), (x + 84.1, y - 2.8)], color=DARK, lw=0))
            s.line((x + 82.5, y - 2.8), (x + 82.5, y - 8.2)), s.frame(x + 79.5, y - 11, ["A"])
        else:
            e = {r["mark"]: r for r in said["rows"] if r["mark"].startswith("E")}
            floors = {r["mark"]: r["says"].split(", ")[-1].split()[0] for r in e.values()}
            s.down(top, y + k * float(floors["E4"]), x - 2 * 15.75 + 9, f"{floors['E4']} at E4", (x - 2 * 15.75, x - 2 * 15.75))
            s.down(top, y + k * float(floors["E2"]), x + 2 * 15.75 - 9, f"{floors['E2']} at E1, E2, E3", (x + 2 * 15.75, x + 2 * 15.75), left=True)
            s.down(top, y + k * pocket["floor"], x + k * wide + 7, number(pocket["floor"], 1), (x + 2 * 28, x + 2 * 38))
            s.across(x + 2 * (19 - 1.7), x + 2 * (19 + 1.7), low + 7, f"4 × Ø{number(3.4, 1)}", (low, low), beside=True)

    # a ball's seat, larger
    pieces, behind = section(part, job["sections"][0][1])
    ball, big, spot = said["ball"], 5.0, np.array([265.0, 143.0])
    seat = lambda p: np.array([spot[0] + big * (p[0] - 34.0), spot[1] + big * p[1]])
    s.axes.set_autoscale_on(False)
    for rings in pieces:
        near = [r for r in rings if r[:, 0].max() > 24]
        if near:
            hatch(s, [np.column_stack([np.clip(r[:, 0], 24.5, None), r[:, 1]]) for r in near], seat)
    for l in behind:
        l = l[l[:, 0] > 24.5]
        if len(l) > 1:
            s.line(*[seat(p) for p in l], over=2)
    s.line(*[seat((34 + ball["d"] / 2 * math.cos(t), ball["middle"] + ball["d"] / 2 * math.sin(t))) for t in np.linspace(0, 2 * math.pi, 90)], dash=(2, 1), colour=GREY)
    s.line(seat((34, -2)), seat((34, part.thick + 2)), colour=GREY, dash=(5, .8, .8, .8))
    s.line(seat((25, 0)), seat((42.5, 0)), colour=GREY, dash=(2, 1))
    top = seat((34, ball["below"]))[1]
    s.line(seat((34, ball["below"])), (spot[0] + 47, top))
    s.down(spot[1], top, spot[0] + 45, "", (spot[0] + 30, None))
    s.words(spot[0] + 48, (spot[1] + top) / 2, f"{number(ball['below'])} {ball['ask']} down to the top of a ball Ø{ball['d']:.2f} laid in", clear=True)
    s.across(*(seat((34 + v, 0))[0] for v in (-4.1, 4.1)), spot[1] - 9, f"Ø{number(8.2, 1)} {ask['hole']}", (spot[1] + 16, spot[1] + 16), tone("hole"))
    s.leader(seat((34 + 2.9, ball["middle"] + 2.9)), (spot[0] + 36, spot[1] + 34), (spot[0] + 46, spot[1] + 34), text=f"cone of {number(ball['cone'], 0)}°")
    s.words(spot[0], spot[1] - 17, "A ball's seat, B, 5:1", 9, across="center", weight="bold")
    s.words(spot[0] + 48, spot[1] - 4, "from the plane of the places round C1, C2 and C3", 8)

    # the whole of it, from the back and a little from below
    eye, right = -part.away * .75 + part.x * .45 - part.y * .5, np.cross(part.y, -part.away * .75 + part.x * .45)
    for l in part.lines(part.shape, eye, right):
        s.line(*[(384 + .62 * p[0], 168 - .62 * p[1]) for p in l], over=2)

    table(s, said, 11.0, 214.0)
    notes(s, part, said, 222.0, 196.0)
    title(s, part, said)
    keep(s, part, said)


def keep(s, part, said):
    """The sheet as PDF and as a picture into docs/drawings."""
    from PIL import Image
    DOCS.mkdir(parents=True, exist_ok=True)
    name, to, shot = part.job["name"], DOCS / part.file.stem, io.BytesIO()
    s.figure.savefig(to.with_suffix(".pdf"), metadata=dict(Title=f"{part.job['title']}, {part.job['number']}", Creator="CAD/drawing.py", CreationDate=None))
    s.figure.savefig(shot, format="png", dpi=150)
    plt.close(s.figure)
    Image.open(shot).convert("RGB").quantize(32, dither=Image.Dither.NONE).save(to.with_suffix(".png"), optimize=True)
    row = dict(name=name, file=to.name, title=part.job["title"], number=part.job["number"], cut=part.job["cut"], of=mark(name))
    MADE.write_text(json.dumps(dict(sorted((made() | {cam.slug(name): row}).items())), indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(f"{name}: docs/drawings/{to.name}.pdf. Not answered yet: {', '.join(said['open']) or 'nothing'}")


def made():
    return json.loads(MADE.read_text(encoding="utf-8")) if MADE.is_file() else {}


def wanted():
    """Every part that a shop makes for us from metal: the milled, the turned and the sawn ones."""
    return [p["name"] for kind in ("clampings", "turning") for p in tomllib.loads((solids.CAD / f"{kind}.toml").read_text(encoding="utf-8")).values()]


def first_page():
    there, names = made(), wanted()
    rows = [there[cam.slug(n)] for n in names if cam.slug(n) in there]
    out = ["# Shop drawings", "One sheet for each metal part that a shop makes for us, A3, with the same name as the part's STEP file. The shape is the STEP file's; the sheet says what has to be hit. "
           "A click on a picture opens the PDF. How each part is best held and cut is in [How each part is made](../making-sheets/README.md).",
           "They are written by [`CAD/drawing.py`](../../CAD/drawing.py): it measures every size on the drawn part, takes every tolerance from [the table of tolerances](../accuracy.md#what-the-shop-drawings-must-ask), "
           "and stops at a face of the part that no word names. So nothing is changed here by hand. `python CAD/drawing.py current` tells which drawing is older than its part.",
           "**No drawing goes to a shop before a second reader has gone over it.** The last column says for which that is done; it empties by itself when anything on the sheet changes.",
           sheet.beside(["", "Part", "Cut from", "Second reader"], *([f'<a href="{r["file"]}.pdf"><img src="{r["file"]}.png" alt="{r["title"]}" width="300"></a>', f"[{r['title']}]({r['file']}.pdf)<br>{r['number']}",
                                                                    r["cut"], day(was_read(r["name"])) or "not yet"] for r in rows))]
    if left := [n for n in names if cam.slug(n) not in there]:
        out += ["## Without a drawing so far", sheet.sentence(", ".join(left))]
    (DOCS / "README.md").write_text("\n\n".join(out) + "\n", encoding="utf-8", newline="\n")


def day(d):
    return f"{d.day} {d:%B %Y}" if d else ""


def behind():
    """Which drawings do not belong to the parts, words and tolerances as they are now; nothing if all do."""
    there, now, out = made(), {k: v["name"] for k, v in jobs().items()}, []
    old = [n for slug, n in now.items() if slug in there and there[slug]["of"] != mark(n)]
    out += [f"{', '.join(old)}: older than the part, its words or its tolerances, python CAD/drawing.py"] * bool(old)
    out += [f"{n}: not drawn yet, python CAD/drawing.py" for slug, n in now.items() if slug not in there]
    out += [f"{r['name']}: a drawing that CAD/drawings.toml does not know any more" for slug, r in there.items() if slug not in now]
    files = {f"{r['file']}.{kind}" for r in there.values() for kind in ("pdf", "png")} | {"README.md", MADE.name}
    lie = {f.name for f in DOCS.iterdir()} if DOCS.is_dir() else set()
    return out + [f"docs/drawings/{f}: missing" for f in sorted(files - lie)] + [f"docs/drawings/{f}: belongs to no drawing" for f in sorted(lie - files)]


def table(s, said, x, y):
    """Where each place is: from the middle, right and up as the main view shows it."""
    ends, high = [0, 12, 29, 46, 60, 76, 202], 3.75
    for a, words in zip(ends, ["", "right", "up", "off the middle", "", "what"]):
        if words:
            s.words(x + a + 1, y + high / 2, words, 6.5, colour=GREY)
    s.line((x, y + high), (x + ends[-1], y + high))
    rows, y = said["rows"], y + high
    for i, r in enumerate(rows):
        m = y + high * (i + .5)
        s.words(x + 1, m, r["mark"], 7.5, weight="bold")
        for a, v in [(ends[2] - 2, f"{r['at'][0]:.2f}"), (ends[3] - 2, f"{r['at'][1]:.2f}"), (ends[4] - 3, f"{np.linalg.norm(r['at']):.0f}"), (ends[5] - 3, f"{number(angle(r['at']), 1)}°")]:
            s.words(x + a, m, v.replace("-", "−"), 7.5, across="right", colour=DARK if a < ends[3] else GREY)
        if i == 0 or rows[i - 1]["says"] != r["says"]:
            s.words(x + ends[5] + 1, m, r["says"], 7.5)
        if i + 1 == len(rows) or rows[i + 1]["hole"] is not r["hole"]:
            s.line((x, y + high * (i + 1)), (x + ends[-1], y + high * (i + 1)), colour=GREY)
    placed = [i for i, r in enumerate(rows) if r["place"]]
    m, colour = y + high * (placed[0] + placed[-1] + 1) / 2, OPEN if "pattern" in said["open"] else DARK
    at = s.frame(x + ends[5] + 94, m, ["place", rows[placed[0]]["place"], "A"], 7.5)
    s.words(at + 1.5, m - 1.8, f"these {len(placed)}", 7, colour=colour), s.words(at + 1.5, m + 1.8, "as one", 7, colour=colour)


def notes(s, part, said, x, y):
    job, ball = part.job, said["ball"]
    rows = [f"The shape is {part.file.name}, threads there at core size. This sheet says what has to be hit. Sizes in mm; without a tolerance: ISO 2768-m "
            "(±0.1 up to 6, ±0.2 up to 30, ±0.3 up to 120).",
            *(n.format(ball=f"{number(ball['below'])} {ball['ask']}") for n in job["notes"]),
            "Every edge broken 0.2 to 0.5, those of the front as well; corners where three faces meet blunted to R1 by hand.",
            "Bare metal as machined, no coating, no blasting. Delivered clean and free of oil."]
    for i, n in enumerate(rows):
        s.words(x, y + .2, f"{i + 1}", 7.5, up="top", weight="bold")
        y = s.text(x + 5, y, n, 7.5, 184) + .7
    if said["open"]:
        s.text(x + 5, y + .4, "Blue: proposed, not decided yet.", 7.5, 184, OPEN, "bold")


def title(s, part, said):
    x, y, w, h = 220.0, 256.0, A3[0] - 7 - 220.0, A3[1] - 7 - 256.0
    s.axes.add_patch(plt.Rectangle((x, y), w, h, fc="white", ec=DARK, lw=THICK / 25.4 * 72, zorder=1))
    for a, b in [((x + 78, y), (x + 78, y + h)), ((x + 146, y), (x + 146, y + h)), ((x, y + 17), (x + w, y + 17))]:
        s.line(a, b)
    s.words(x + 3, y + 6, part.job["title"], 15, weight="bold")
    s.words(x + 3, y + 13, f"{part.job['number']}   ·   OpenMechArm", 8, colour=GREY)
    s.words(x + 81, y + 3.5, "Material", 6.5, colour=GREY)
    s.text(x + 81, y + 5.4, "EN AW-6061-T651", 9, weight="bold")
    s.text(x + 81, y + 10, part.job["from"], 6.5, 63)
    s.words(x + 149, y + 3.5, "Sheet", 6.5, colour=GREY)
    s.text(x + 149, y + 5.4, "A3, 1 of 1", 9)
    s.words(x + 149, y + 13, "scale 2:1", 8)
    s.words(x + 3, y + 20.5, "File", 6.5, colour=GREY)
    s.words(x + 3, y + 25, part.file.name, 8.5)
    s.words(x + 3, y + 30, f"its fingerprint {hashlib.sha256(part.file.read_bytes()).hexdigest()[:12]}", 6.5, colour=GREY)
    read = day(was_read(part.job["name"]))
    s.words(x + 81, y + 20.5, "State", 6.5, colour=GREY)
    s.words(x + 81, y + 25, "Gone over by a second reader" if read else "Not for a shop yet", 8.5, weight="bold")
    s.words(x + 81, y + 28.5, read or "no second reader has gone over it", 6.5, colour=GREY)
    s.words(x + 81, y + 31.8, f"the part as drawn on {sheet.drawn_on(part.job['name'])}", 6.5, colour=GREY)
    s.words(x + 149, y + 20.5, "First angle", 6.5, colour=GREY)
    a, m = x + 153, y + 27             # the sign for it: a cone from the side, and to its right as seen from the left
    s.line((a, m - 2), (a + 8, m - 3.4), (a + 8, m + 3.4), (a, m + 2), (a, m - 2))
    for r in (2.0, 3.4):
        s.line(*[(a + 16 + r * math.cos(t), m + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 50)])
    s.line((a - 1.5, m), (a + 21, m), colour=GREY, dash=(3, .8, .8, .8))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    names = [v["name"] for v in jobs().values()]
    if sys.argv[1:] == ["current"]:
        left = behind()
        for n in names:
            try:
                described(n)
            except SystemExit as e:
                left.append(str(e))
        print("".join(f"FAIL  {q}\n" for q in left) + f"{len(made())} drawings in docs/drawings\nVerdict: {'FAIL' if left else 'pass'}")
        return 1 if left else 0
    for name in sys.argv[1:] or names:
        draw(name)
    first_page()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
