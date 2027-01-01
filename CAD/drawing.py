"""The shop drawing of a made part: an A3 sheet or more as PDF, with the same name as the part's STEP file, in docs/drawings.

  python CAD/drawing.py                   every part of CAD/drawings.toml
  python CAD/drawing.py "tool plate"      one part: its PDF, its picture and the first page there, README.md
  python CAD/drawing.py current           holds each part against its drawing's words, and tells which drawing is older than its part, its words or its tolerances
  python CAD/drawing.py look "tool plate" its picture alone, into out/making, for whoever writes the words

The shape is the STEP file's. The sheet says what the shop has to hit: each size is measured on the part, never typed, and each tolerance has to stand in
docs/accuracy.md. The holes list themselves: size, depth and what lies in what are read from the part, a thread is known by its core. It stops where the part and
the words no longer agree: a place that is gone, one hole more or fewer, or another number of faces that no word names.
What it cannot tell is whether a tolerance is missing. So a second reader goes over each sheet, and CAD/drawings.toml notes which version they read (`read`): the sheet
says so only as long as nothing on it has changed since. Where little changed after the reader's yes, the master coordinator may go over just that and accept it (`accepted`), and the
sheet says that instead.
Nor does it see a condition that is added to a note in docs/mechanics.md: of such a note it looks up the figures that a sheet asks, and nothing else.

There are two kinds of sheet, until every part has the first (docs/todo.md, v3):
- with dimension lines (`lined = true`), as a shop wants it: every size on its line, a hole's data at the end of a line to it, no table and no letters. It also stops where a hole has no line that says what
  it is or no size that says where it is, where two sizes give one place, and where words run into each other or into the part. Its few words are in English and Chinese side by side.
- with a table of the holes and notes, which JLC sent back on 1 January 2027. It is there twice in its PDF, in English and then in Chinese: the same lines, sizes and tolerances, and every word from
  CAD/drawings_zh.toml. A word that has none there stops the drawing. So the two never say different things, but for a wrong word.

The same sheet gives the same picture each time, to the byte. But the pictures in docs/drawings are kept in 96 colours, and one changed letter shifts that choice of colours:
then greys all over the sheet differ by up to 9 of 255, and no line has moved. So two versions are held against each other in full colour, both drawn anew, and not by these files.
"""

from __future__ import annotations

import copy
import hashlib
import io
import json
import math
import re
import sys
import tomllib
from datetime import datetime
from functools import lru_cache

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import PathPatch
from matplotlib.path import Path
from OCP.Bnd import Bnd_Box
from OCP.BRepAdaptor import BRepAdaptor_Curve, BRepAdaptor_Surface
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepLib import BRepLib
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
import dims
import fasteners
import mill
import room
import sheet
import solids
from screws import HOLDERS

DOCS = solids.REPO / "docs" / "drawings"
MADE = DOCS / "made.json"        # of each drawing: the part, and what it was made from
A3 = (420.0, 297.0)
THICK, THIN = .5, .22            # mm, the lines
DARK, GREY, OPEN = "#111418", "#6b727d", "#0b57d0"
HIT = .006                       # mm: a size on the part is the one that is meant
LETTERS = "BCDEFGHJKLNPR"        # of the holes. No M, as "M3" beside a hole reads as a thread. A, X, Y and Z are faces that others are measured from, S to W cuts
PLAIN = .5                       # of its diameter: so much at the floor of a closed thread may stay without one (skill design-for-cnc), unless its screw goes further in
SIGNS = {"flat": "⏥", "square": "⊥", "parallel": "∥"}
HAN = "DengXian"                 # the font for Chinese, which comes with Windows; all other signs stay in the first one
plt.rcParams["font.family"] = ["DejaVu Sans", HAN, "Segoe UI Symbol"]           # the last, which comes with Windows too, for the sign of a flat counterbore
plt.rcParams["pdf.fonttype"] = 42
plt.rcParams["hatch.linewidth"] = .35


# ------------------------------------------------------------------ its two languages

tongue, lacking = "en", []          # the one that is drawn just now; and the words that have no Chinese yet


@lru_cache
def chinese():
    from matplotlib import font_manager
    if not any(q.name == HAN for q in font_manager.fontManager.ttflist):
        raise SystemExit(f"no font {HAN} here, for the Chinese sheets")
    return tomllib.loads((solids.REPO / "CAD" / "drawings_zh.toml").read_text(encoding="utf-8"))


def tell(words):
    """These words in the language that is drawn. A part's own go through here before their places are filled in, the script's own too."""
    if tongue == "en":
        return words
    if words not in chinese() and re.search(r"[a-z]{2}", re.sub(r"[{<]\w+[}>]", "", words)):
        lacking.append(words)
    return chinese().get(words, words)


def told(job):
    """A part's words in the language that is drawn."""
    said = ("text", "title", "is", "says", "also", "through", "beside", "from")
    turn = lambda v, k="": {q: turn(w, q) for q, w in v.items()} if isinstance(v, dict) else [turn(w, k) for w in v] if isinstance(v, list) else tell(v) if isinstance(v, str) and k in said else v
    return {k: tell(v) if k in ("edges", "surface", "waits", "from", "metal") else [tell(n) for n in v] if k == "notes" else turn(v, k) for k, v in job.items()}


def amount(ask):
    return ask if tongue == "en" else ask.replace(" to ", "～")


def joined(words):
    return (" and " if tongue == "en" else "、").join(words)


# ------------------------------------------------------------------ the part

xyz = lambda v: np.array([v.X(), v.Y(), v.Z()])
is_ = lambda a, b: abs(a - b) < HIT


class Part:
    def __init__(self, job):
        self.raw, self.job, self.name, self.file = job, job, job["name"], cam.step_file(job["name"])
        self.shape = solids.step(self.file)
        self.faces = list(solids.faces(self.shape))
        self.named, self.said, self.seen = set(), [], {}         # `seen`: its lines and cuts, which both languages have alike
        self.middle = np.array([(a + b) / 2 for a, b in zip(*self.box())])

    def box(self, face=None):
        b = Bnd_Box()
        BRepBndLib.AddOptimal_s(face or self.shape, b, False, False)
        return xyz(b.CornerMin()), xyz(b.CornerMax())

    def rim(self, face):
        """Points round a face: for a view that is turned against the part's own box."""
        out, e = [], TopExp_Explorer(face, TopAbs_EDGE)
        while e.More():
            out += list(points(TopoDS.Edge(e.Current())))
            e.Next()
        return out

    def stop(self, words):
        raise SystemExit(f"{self.name}: {words}")


class View:
    """The part as one looks at it: x to the right, y up, depth away from the eye, from the view's own zero."""

    def __init__(self, part, spec):
        self.part, self.spec, self.key = part, spec, spec["key"]
        self.away, self.y = (cam.unit(d) if isinstance(d, str) else np.array(d) / np.linalg.norm(d) for d in (spec["look"], spec["up"]))
        self.x, self.zero = np.cross(self.away, self.y), np.zeros(3)
        self.faces = [self.read(f) for f in part.faces]
        near = min(f["low"] for f in self.faces) + spec.get("depth_from", 0.0)
        if "middle" in spec:
            at = next((f["at"] for f in sorted((f for f in self.faces if f["kind"] == "round"), key=lambda f: not f["hollow"]) if is_(2 * f["r"], spec["middle"])), None)
            if at is None:
                part.stop(f"no Ø{spec['middle']} to count from")
        else:                                       # from the part's left and lower edge
            at = np.min([f["box"][0] for f in self.faces], axis=0)
            for i, places in enumerate(spec.get("zero", {}).get(q, []) for q in "xy"):         # or from a face, or halfway between two
                for q in places:
                    if not any(f["kind"] == "wall" and abs(f["n"][i]) > .999 and is_(f["c"] * f["n"][i], at[i] + q) for f in self.faces):
                        part.stop(f"view {self.key}: no face at {q} for its zero")
                at[i] += np.mean(places) if places else 0
        self.zero = at[0] * self.x + at[1] * self.y + near * self.away
        self.faces = [self.read(f) for f in part.faces]
        self.low, self.high = np.min([f["box"][0] for f in self.faces], axis=0), np.max([f["box"][1] for f in self.faces], axis=0)
        self.thick = max(f["high"] for f in self.faces)

    def flat(self, p):
        p = np.asarray(p, float) - self.zero
        return np.array([p @ self.x, p @ self.y, p @ self.away])

    def read(self, face):
        a = BRepAdaptor_Surface(face)
        ends = np.array([self.flat(p) for p in (self.part.box(face) if (np.abs(self.y) > .999).any() and (np.abs(self.away) > .999).any() else self.part.rim(face))])
        lo, hi = ends.min(0), ends.max(0)
        out, kind = dict(face=face, low=lo[2], high=hi[2], box=(lo[:2], hi[:2])), a.GetType()
        side = -1 if face.Orientation() == TopAbs_REVERSED else 1
        if kind == KIND.GeomAbs_Plane:
            pl = a.Plane()
            n, p = side * (1 if pl.Position().Direct() else -1) * xyz(pl.Axis().Direction()), self.flat(xyz(pl.Location()))
            n = np.array([n @ self.x, n @ self.y, n @ self.away])
            if abs(n[2]) > .999:
                return out | dict(kind="floor", deep=p[2], seen=n[2] < 0)
            return out | (dict(kind="wall", n=n[:2], c=float(n[:2] @ p[:2])) if abs(n[2]) < .001 else dict(kind="slope", lean=math.degrees(math.acos(abs(n[2])))))
        if kind in (KIND.GeomAbs_Cylinder, KIND.GeomAbs_Cone):
            q = a.Cylinder() if kind == KIND.GeomAbs_Cylinder else a.Cone()
            if abs(xyz(q.Axis().Direction()) @ self.away) < .999:
                return out | dict(kind="other") | (dict(lies=q.Radius()) if kind == KIND.GeomAbs_Cylinder else {})
            out |= dict(at=self.flat(xyz(q.Axis().Location()))[:2], hollow=(face.Orientation() == TopAbs_REVERSED) == q.Position().Direct())
            if kind == KIND.GeomAbs_Cylinder:
                return out | dict(kind="round", r=q.Radius())
            half, tip = abs(q.SemiAngle()), self.flat(xyz(q.Apex()))[2]
            wide = [2 * abs(tip - out[k]) * math.tan(half) for k in ("low", "high")]
            return out | dict(kind="cone", half=math.degrees(half), tip=tip, wide=max(wide), end=min(wide))
        return out | dict(kind="other")

    def take(self, what, test, count=None):
        """The faces that fit, now named on the sheet."""
        got = [i for i, f in enumerate(self.faces) if test(f)]
        if not got or (count and len(got) != count):
            self.part.stop(f"{what}: {len(got)} on the part, {count or 'some'} meant in CAD/drawings.toml")
        self.part.named |= set(got)
        return [self.faces[i] for i in got]

    def at_line(self, axis, v):
        """What stands at this place along x or y: a wall across it, or a round that reaches just so far."""
        return lambda f: f["kind"] == "wall" and abs(f["n"][axis]) > .999 and is_(f["c"] * np.sign(f["n"][axis]), v) or \
            f["kind"] == "round" and (is_(f["at"][axis] + f["r"], v) or is_(f["at"][axis] - f["r"], v))

    def lines(self, shape=None, eye=None, right=None):
        """What one sees: the lines without the hidden ones, as points in the picture's own x and y."""
        same = (self.key, None if shape is None else id(shape), None if eye is None else tuple(eye), None if right is None else tuple(right))
        if same in self.part.seen:
            return self.part.seen[same]
        algo = HLRBRep_Algo()
        algo.Add(self.part.shape if shape is None else shape)
        algo.Projector(HLRAlgo_Projector(gp_Ax2(solids.pnt(self.zero), solids.direction(-self.away if eye is None else eye), solids.direction(self.x if right is None else right))))
        algo.Update()
        algo.Hide()
        seen, out = HLRBRep_HLRToShape(algo), []
        for some in (seen.VCompound(), seen.OutLineVCompound()):
            if some is None or some.IsNull():
                continue
            BRepLib.BuildCurves3d_s(some)
            e = TopExp_Explorer(some, TopAbs_EDGE)
            while e.More():
                out.append(points(TopoDS.Edge(e.Current()))[:, :2])
                e.Next()
        self.part.seen[same] = out
        return out


def points(edge):
    c = BRepAdaptor_Curve(edge)
    d = GCPnts_TangentialDeflection(c, .05, .01)
    out = np.array([xyz(d.Value(i)) for i in range(1, d.NbPoints() + 1)])
    return out[::-1] if edge.Orientation() == TopAbs_REVERSED else out


def angle(p):
    """Degrees from up, clockwise."""
    return math.degrees(math.atan2(p[0], p[1])) % 360


def out_at(degrees, r):
    return r * np.array([math.sin(math.radians(degrees)), math.cos(math.radians(degrees))])


def number(v, places=2):
    return (f"{round(v, places) + 0.0:.{places}f}".rstrip("0").rstrip(".") or "0").replace("-", "−")


# ------------------------------------------------------------------ its holes, which list themselves

def stacks(part):
    """Every hole of the part with all its widths: pieces on one line that touch. World places."""
    left, out = [h | dict(d=round(2 * h["r"], 2)) for h in mill.holes(part.shape)], []
    while left:
        one = [left.pop(0)]
        grew = True
        while grew:
            grew = False
            for h in list(left):
                if any(abs(abs(h["axis"] @ o["axis"]) - 1) < 1e-6 and np.linalg.norm(np.cross(h["at"] - o["at"], o["axis"])) < HIT
                       and abs((h["at"] - o["at"]) @ o["axis"]) < (h["height"] + o["height"]) / 2 + 3.0 for o in one):
                    left = [q for q in left if q is not h]
                    one.append(h)
                    grew = True
        out.append(one)
    return out


def listed(part, views):
    """The holes in groups of the same kind, each with a letter: [dict(mark, view, says, spots, rule)]."""
    rules, groups = part.job.get("hole", []), {}
    probe = solids.Probe(part.shape)
    for one in stacks(part):
        axis = one[0]["axis"]
        if min(h["d"] for h in one) > part.job.get("bores", 13.6):                       # a bore is a size of its own, not a hole in the table
            continue
        fits = []
        for v in views:
            if not v.spec.get("holes", True) or abs(axis @ v.away) < .999 or np.linalg.norm(v.flat(one[0]["at"])[:2]) > v.spec.get("near", 1e4):
                continue                            # `near`: the view lists only the holes so far round its own middle, and those before any other view
            pieces = sorted((v.flat(h["at"])[2] - h["height"] / 2, v.flat(h["at"])[2] + h["height"] / 2, h["d"]) for h in one)
            p = one[0]["at"] + axis * ((v.flat(one[0]["at"])[2] * -(axis @ v.away)) + (axis @ v.away) * (pieces[0][0] - .1))
            u = np.roll(axis, 1)                # into all of its width: through a slot in its floor only its middle is seen
            seen = all(probe.free(p + .45 * pieces[0][2] * (math.cos(t) * u + math.sin(t) * np.cross(axis, u)), -v.away) for t in np.radians(range(0, 360, 45)))
            fits.append((not seen, "near" not in v.spec, pieces[0][2] < pieces[-1][2], v, pieces))
        if not fits:
            part.stop(f"no view looks into the hole Ø{one[0]['d']} at {one[0]['at'].round(1)}")
        v, pieces = min(fits, key=lambda q: q[:3])[3:]
        end = one[0]["at"] + axis * ((axis @ v.away) * (pieces[-1][1] + .1 - v.flat(one[0]["at"])[2]))
        inside = probe.metal(end) or probe.metal(end + .3 * pieces[-1][2] * np.cross(axis, np.roll(axis, 1)))
        groups.setdefault((v.key, tuple((round(a, 2), round(b, 2), d) for a, b, d in pieces), bool(inside)), []).append((v, v.flat(one[0]["at"])[:2]))
    out, by = [], {v.key: v for v in views}
    for (key, pieces, closed), spots in groups.items():
        v = spots[0][0]
        rule = next((r for r in rules if r.get("view", key) == key and is_(r["d"], min(p[2] for p in pieces)) and all(is_(r[k], q) for k, q in (("deep", pieces[-1][1] - pieces[0][0]), ("wide", max(p[2] for p in pieces)), ("starts", pieces[0][0])) if k in r)
                     and ("from_x" not in r or min(s[1][0] for s in spots) > r["from_x"])), {})
        out.append(dict(view=v, pieces=pieces, closed=closed, rule=rule, spots=[s[1] for s in spots]))
    for rule in part.job.get("spot", []):                       # not holes, but places all the same: the ends of slots, studs
        v = by[rule["view"]]
        got = v.take(f"{rule['says']}, Ø{rule['d']}", lambda f: f["kind"] == "round" and is_(2 * f["r"], rule["d"]) and f["hollow"] == rule.get("hollow", True) and all(is_(f[k], q) for k, q in rule.get("deep", {}).items()))
        spots = [p for p in {tuple(f["at"].round(2)): f["at"] for f in got}.values() if not (rule.get("bare") and any(o["view"] is v and np.linalg.norm(p - q) < HIT for o in out for q in o["spots"]))]
        out.append(dict(view=v, pieces=((got[0]["low"], got[0]["high"], round(2 * got[0]["r"], 2)),), closed=False, rule=rule, spots=spots, spot=True))
    order = {v.key: i for i, v in enumerate(views)}
    out.sort(key=lambda g: (order[g["view"].key], ("spot" in g, rules.index(g["rule"]) if g["rule"] in rules else 99), -len(g["spots"]), g["pieces"]))
    for letter, g in zip(LETTERS, out):
        g["mark"], v = letter, g["view"]
        g["tip"] = max((v.flat(tip)[2] for head, tip in driven(part.name) if (tip - head) @ v.away > .99 * np.linalg.norm(tip - head) and any(np.linalg.norm(v.flat(tip)[:2] - p) < .3 for p in g["spots"])), default=0.0)
        if "count" in g["rule"] and g["rule"]["count"] != len(g["spots"]):
            part.stop(f"{len(g['spots'])} holes at {letter}, {g['rule']['count']} meant in CAD/drawings.toml")
        r = [np.linalg.norm(p) for p in g["spots"]]
        g["round"] = 2 * r[0] if len(r) > 2 and max(r) - min(r) < .02 and "middle" in v.spec else None
        g["spots"].sort(key=(lambda p: round(angle(p), 1) % 360) if g["round"] else (lambda p: (-round(p[1], 1), p[0])))
        if "spot" in g:
            g["says"] = g["rule"]["says"].format(d=number(g["pieces"][0][2]), r=number(g["pieces"][0][2] / 2), deep=number(g["pieces"][0][1] - g["pieces"][0][0]))
            continue
        widest = max(p[2] for p in g["pieces"]) / 2
        near = lambda f, wide=widest: any(np.abs((f["box"][0] + f["box"][1]) / 2 - p).max() < HIT and (f["box"][1] - f["box"][0]).max() < 2 * wide + HIT for p in g["spots"])
        mouth = lambda f: is_(f["high"], g["pieces"][0][0]) or is_(f["low"], g["pieces"][-1][1])           # a bevel at one of its two ends, which its words name. Any other needs a word of its own
        own = lambda f: f["kind"] in ("round", "cone") and any(np.linalg.norm(f["at"] - p) < HIT for p in g["spots"]) and (mouth(f) if f["kind"] == "cone" else any(is_(2 * f["r"], q[2]) for q in g["pieces"]))
        v.take(f"hole {letter}", lambda f: own(f) or f["kind"] == "floor" and near(f) and any(g["pieces"][0][0] - HIT <= f["deep"] <= q[1] + HIT for q in g["pieces"]))
        end, at = g["pieces"][-1][1], g["spots"][0]
        g["left"] = min((f["deep"] - end for f in v.faces if f["kind"] == "floor" and f["deep"] > end + HIT and (f["box"][0] - HIT < at).all() and (at < f["box"][1] + HIT).all()), default=0.0)       # the metal that stays behind it
        g["cones"] = [f for f in v.faces if f["kind"] == "cone" and own(f)]
        g["says"] = says(g, g["cones"])
    if len(out) > len(LETTERS):
        part.stop("more kinds of holes than letters")
    return out


@lru_cache
def of_the_arm():
    return [(a, b) for g in fasteners.rods() for a, b, _ in g["rods"][::2]]


def driven(name):
    """The screws of the arm, or for the touch probe's post those of its holder: under its head and at its tip, in the frame the part is drawn in."""
    if name != "probe post":
        return of_the_arm()
    long, (pieces, posts, top) = HOLDERS["touch probe's holder, plate to its posts"][0], room.tool_change.holder_parts(room.tool_change.HOLDERS["on_base"])
    return [(np.array([x, y, z]), np.array([x, y, z + way * long])) for x, y in posts for z, way in ((dims.POST_HEAD_SINK, 1), (top - pieces[1][2][2], -1))]


def says(g, cones):
    """What a hole is, in words, from its widths and depths."""
    p = [dict(top=a, end=b, d=d) for a, b, d in g["pieces"]]
    here, there = (next((c for c in cones if is_(c[k], q)), None) for k, q in (("high", p[0]["top"]), ("low", p[-1]["end"])))
    first, last = here["low"] if here else p[0]["top"], there["high"] if there else p[-1]["end"]            # its depths count from the face, not from the foot of a bevel
    small = min(p, key=lambda q: q["d"])
    thread, i = cam.TAP.get(small["d"]), p.index(small)
    deep, d = number(small["end"] - first), number(small["d"])
    if "fit" in g["rule"]:                      # how wide it has to come out: two sizes, or what may be off
        fit = amount(g["rule"]["fit"]["ask"])
        d = fit if fit[0].isdigit() else f"{d} {fit}"
    if "says" in g["rule"]:
        if cones and "{end}" not in g["rule"]["says"]:
            raise SystemExit(f"CAD/drawings.toml: hole {g['mark']} has a bevel at its mouth that its words leave out")
        return g["rule"]["says"].format(deep=deep, first=number(first, 1), d=d, end=number(min((c["end"] for c in cones), default=0), 1), last=number(small["end"] - small["top"], 1), floor=number(p[-1]["end"]),
                                        wide=number(p[0]["d"]), before=number(p[0]["end"] - first), left=f"{g['left']:.1f}", ask=g["rule"].get("ask", ""))
    through = g["rule"].get("through", tell("through"))
    if thread:
        out = tell("{thread} {through}, core Ø{d}") if not g["closed"] else tell("{thread}, thread at least {full} deep, core Ø{d} {deep} deep")
        out = out.format(thread=thread, through=through, d=d, deep=deep, full=number(max(small["end"] - PLAIN * float(thread[1:]), g["tip"]) - first, 1))
    else:
        out = (tell("Ø{d} {through}") if not g["closed"] else tell("Ø{d} {deep} deep")).format(d=d, through=through, deep=deep)
    for q in p[:i]:
        out += tell("; before it Ø{d}, {deep} deep" if thread else "; sunk Ø{d}, {deep} deep, flat floor").format(d=number(q["d"]), deep=number(q["end"] - first))
    for q in p[i + 1:]:
        out += tell("; from the other side Ø{d}, {deep} deep" if thread else "; from the other side Ø{d}, {deep} deep, flat floor").format(d=number(q["d"]), deep=number(last - q["top"]))
    for c, where in ((here, "; its mouth bevelled {deep} × {half}°"), (there, "; on the other side its mouth bevelled {deep} × {half}°")):
        out += tell(where).format(deep=number(c["high"] - c["low"]), half=number(c["half"], 1)) if c else ""
    if first > HIT and g["rule"].get("tell_from", False):
        out += tell("; it begins {first} deep").format(first=number(first, 1))
    return out + (tell("; ") + g["rule"]["also"] if "also" in g["rule"] else "")


# ------------------------------------------------------------------ what the sheet says

def with_letters(part, groups):
    """A row's letter follows from the holes the part has, so words name a row by its `key`: <key> becomes the letter it has now. A letter typed by hand is stopped."""
    marks = {}
    for g in groups:
        if "key" in g["rule"]:
            marks.setdefault(g["rule"]["key"], []).append(g["mark"])
    letters = "".join(g["mark"] for g in groups)
    typed = re.compile(rf"(?<![\w{{.<])(?!J[1-6]\b|H[78]\b|M\d|R[\d{{ ])[{letters or '-'}]\d?(?![\w}}°])")

    def put(text):
        if tongue == "en" and (by_hand := typed.search(text)):
            part.stop(f"\"{by_hand[0]}\" in \"{text[:60]}\" is a row's letter typed by hand. Give the row a `key` and write <key>")
        if lost := [k for k in re.findall(r"<(\w+)>", text) if k not in marks]:
            part.stop(f"no row has the key {lost[0]}, which \"{text[:60]}\" names")
        return re.sub(r"<(\w+)>", lambda m: joined(marks[m[1]]), text)
    job = part.job
    for k in ("from", "edges", "surface", "waits"):
        if k in job:
            job[k] = put(job[k])
    job["notes"] = [put(n) for n in job.get("notes", [])]
    for w in job.get("word", []) + job.get("view", []) + job.get("cut", []) + job.get("datum", []):
        for k in ("text", "title", "is"):
            if k in w:
                w[k] = put(w[k])
    for g in groups:
        g["says"] = put(g["says"])


def jobs():
    return tomllib.loads((solids.REPO / "CAD" / "drawings.toml").read_text(encoding="utf-8"))


@lru_cache
def asked():
    """The rows of docs/accuracy.md by their name, and the notes for the shop drawings in docs/mechanics.md by how they begin, up to the first colon or full stop."""
    read = lambda f: (solids.REPO / "docs" / f).read_text(encoding="utf-8")
    rows = {line.split(" | ")[0][2:]: line for line in read("accuracy.md").splitlines() if line.startswith("| ")}
    notes_ = read("mechanics.md").split("## Notes for the shop drawings")[1].split("\n## ")[0]
    return {k.replace("*", ""): line for k, line in (rows | {re.split(r"[:.]", line[2:])[0]: line for line in notes_.splitlines() if line.startswith("- ")}).items()}


def walk(it):
    for k, v in it.items() if isinstance(it, dict) else ():
        for w in v if isinstance(v, list) else [v]:
            yield from walk(w) if isinstance(w, dict) else [(k, w)]


def mark(part, pages):
    """What a sheet is, as twelve letters: the part, the words that made it, the tolerances in the rows of docs/accuracy.md that they name, and all that stands on it.
    Not the words round such a tolerance, which no sheet prints. Not who has read it."""
    job = {k: v for k, v in jobs()[cam.slug(part.name)].items() if k not in ("read", "accepted", "left")}
    rows = [asked().get(r, "").split(" | ") for r in sorted({v for k, v in walk(job) if k == "row"})]
    return hashlib.sha256(part.file.read_bytes() + json.dumps([job, [r[2] for r in rows if len(r) == 4], [s.written for s in pages]], sort_keys=True, ensure_ascii=False, default=str).encode()).hexdigest()[:12]


def was_read(name, now):
    """The day a second reader found this very version right, or None."""
    return said_of(name, now, "read")


def said_of(name, now, by):
    """The day this very version was found right (`read`, by a second reader) or accepted (`accepted`, by the master coordinator), or None."""
    word = jobs()[cam.slug(name)].get(by)
    return word["on"] if word and word["of"] == now else None


def tolerance(part, spec):
    """The tolerance of a word, which has to stand in the row or note it is taken from. `proof`: how it stands there, if not in the same letters. `stands`: what else of its words has to."""
    text = spec["ask"]
    if spec.get("open"):
        part.said.append(spec.get("text", text))
        return amount(text)
    line = asked().get(spec.get("row"))
    if line is None:
        part.stop(f"neither docs/accuracy.md nor the notes in docs/mechanics.md have \"{spec.get('row')}\"")
    for proof in (spec.get("proof", text), *spec.get("stands", [])):
        if not re.search((r"(?<![\d.])" if proof[0].isdigit() else "") + re.escape(proof.replace(" ", "")) + r"(?![\d.]*\d)", line.replace(" ", "")):
            part.stop(f"{proof} is asked, and \"{spec['row']}\" in docs/accuracy.md or docs/mechanics.md does not say so")
    return amount(text)


class Words(dict):
    def __missing__(self, key):
        raise SystemExit(f"CAD/drawings.toml: no size {{{key}}} is measured there")


def measured(part, view, spec):
    """The faces a word names, and their sizes for its text. `rounds`, `floors`, `walls` (how far from the zero), `wide` (between two walls), `x`, `y` (places of walls or rounds)."""
    out, one = Words(), lambda k: spec[k] if isinstance(spec[k], list) else [spec[k]]
    if "rounds" in spec:
        for i, d in enumerate(one("rounds")):
            got = view.take(f"Ø{d}", lambda f: f["kind"] == "round" and is_(2 * f["r"], d) and ("at" not in spec or min(np.linalg.norm(f["at"] - p) for p in np.reshape(spec["at"], (-1, 2))) < .02))
            out |= {f"d{i or ''}": number(2 * got[0]["r"]), f"r{i or ''}": number(got[0]["r"]), f"n{i or ''}": len({tuple(f["at"].round(2)) for f in got}), f"x{i or ''}": number(got[0]["at"][0]), f"y{i or ''}": number(got[0]["at"][1]),
                    f"places{i or ''}": joined(sorted({f"{number(f['at'][0])} | {number(f['at'][1])}" for f in got}))}
    if "lies" in spec:                                  # a round whose axis does not point at the eye, by its radius: a cut shows it
        out |= dict(lies=number(view.take(f"R{spec['lies']} across the view", lambda f: is_(f.get("lies", 0), spec["lies"]))[0]["lies"]))
    if "floors" in spec:
        for i, d in enumerate(one("floors")):
            got = view.take(f"a floor {d} deep", lambda f: f["kind"] == "floor" and is_(f["deep"], d))
            out |= {f"deep{i or ''}": number(got[0]["deep"]), f"floors{i or ''}": len(got)}
            if "below" in spec:                         # from another face of the same view, as a datum
                out |= dict(below=number(got[0]["deep"] - view.take(f"a floor {spec['below']} deep", lambda f: f["kind"] == "floor" and is_(f["deep"], spec["below"]))[0]["deep"]))
    if "walls" in spec:
        for i, d in enumerate(one("walls")):
            got = view.take(f"a wall {d} off the middle", lambda f: f["kind"] == "wall" and is_(abs(f["c"]), d))
            to = sorted({round(math.degrees(math.atan2(*(f["c"] * f["n"])[::-1])) % 360, 1) % 360 for f in got})             # where they stand, seen from the zero: from the right, against the clock
            out |= {f"off{i or ''}": number(abs(got[0]["c"])), f"walls{i or ''}": len(got), f"angles{i or ''}": ", ".join(f"{number(a, 1)}°" for a in to)}
    if "wide" in spec:
        walls = [(i, f) for i, f in enumerate(view.faces) if f["kind"] == "wall"]
        for i, d in enumerate(one("wide")):
            both = [(a, b) for a, f in walls for b, g in walls if a < b and f["n"] @ g["n"] < -.9999 and is_(abs(f["c"] + g["c"]), d)]
            if not both:
                part.stop(f"no two walls stand {d} apart")
            part.named |= {k for pair in both for k in pair}
            f, g = view.faces[both[0][0]], view.faces[both[0][1]]
            out |= {f"wide{i or ''}": number(abs(f["c"] + g["c"]))}
    for axis, k in enumerate("xy"):
        if k in spec:
            for v in one(k):
                view.take(f"{k} {v}", view.at_line(axis, v))
        if "lean_" + k in spec:                         # where a leaning wall begins or ends. Only by this key: a size that ends there by chance does not name it
            view.take(f"a leaning wall from {k} {spec['lean_' + k]}", lambda f: f["kind"] == "wall" and .001 < abs(f["n"][axis]) < .999 and any(is_(b[axis], spec["lean_" + k]) for b in f["box"]))
    if "bevel" in spec:                                 # a corner taken off, seen from its side: as wide one way as the other
        got = view.take(f"a bevel of {spec['bevel']} × 45°", lambda f: f["kind"] == "wall" and abs(abs(f["n"][0]) - abs(f["n"][1])) < 1e-3 and all(is_(q, spec["bevel"]) for q in f["box"][1] - f["box"][0]))
        out |= dict(bevel=number((got[0]["box"][1] - got[0]["box"][0])[0]))
    if "reach" in spec:                                 # rounds that end so far out round the middle
        got = view.take(f"ends on Ø{spec['reach']}", lambda f: f["kind"] == "round" and not f["hollow"] and is_(2 * (np.linalg.norm(f["at"]) + f["r"]), spec["reach"]))
        out |= dict(reach=number(2 * (np.linalg.norm(got[0]["at"]) + got[0]["r"])), ends=len(got))
    if "cones" in spec:
        for i, d in enumerate(one("cones")):
            got = view.take(f"a cone Ø{d}", lambda f: f["kind"] == "cone" and is_(f["wide"], d))
            out |= {f"cone{i or ''}": number(got[0]["wide"]), f"cone_deep{i or ''}": number(got[0]["high"] - got[0]["low"]), f"half{i or ''}": number(got[0]["half"], 1)}
    if "lead" in spec:                                  # flanks of a screw thread round an axis at this place: how deep a point lies goes with how far round it is
        got = view.take(f"a thread's flank about {spec['lead']}", lambda f: f["kind"] == "other" and lead(view, f, spec["lead"]))
        out |= dict(lead=number(np.mean([lead(view, f, spec["lead"]) for f in got])), axis=" | ".join(number(q) for q in spec["lead"]))
    if "slopes" in spec:
        got = view.take(f"slopes of {spec['slopes']}", lambda f: f["kind"] == "slope" and abs(f["lean"] - spec["slopes"]) < .06 and ("fall" not in spec or is_(f["high"] - f["low"], spec["fall"])))      # `fall`: only those that go so deep
        out |= dict(slope=number(got[0]["lean"], 1), slopes=len(got), fall=number(got[0]["high"] - got[0]["low"]))
    return out


def lead(view, f, about):
    """The lead of the thread that this face is a flank of; none if it is not one about this axis."""
    p = np.array([view.flat(q) for q in view.part.rim(f["face"])])
    round_ = np.unwrap(np.arctan2(p[:, 1] - about[1], p[:, 0] - about[0]))
    round_ = (round_ - round_[0] + math.pi) % (2 * math.pi) - math.pi
    (a, b), *_ = np.linalg.lstsq(np.column_stack([np.ones(len(p)), round_]), p[:, 2], rcond=None)
    return abs(b) * 2 * math.pi if np.abs(a + b * round_ - p[:, 2]).max() < HIT and abs(b) > HIT else None


# ------------------------------------------------------------------ the sheet

class Sheet(sheet.Page):
    """An A3 sheet measured in mm from its upper left corner."""

    lined = False

    def __init__(self):
        self.figure = plt.figure(figsize=(A3[0] / 25.4, A3[1] / 25.4), dpi=200)         # as it is saved: words are as wide as measured
        self.axes = self.figure.add_axes([0, 0, 1, 1])
        self.axes.set(xlim=(0, A3[0]), ylim=(A3[1], 0))
        self.axes.axis("off")
        self.pen = self.figure.canvas.get_renderer()
        self.axes.set_autoscale_on(False)
        self.axes.add_patch(plt.Rectangle((7, 7), A3[0] - 14, A3[1] - 14, fc="none", ec=DARK, lw=THICK / 25.4 * 72))
        self.written = []                           # every word on it

    def line(self, *points, wide=THIN, colour=DARK, dash=None, over=4):
        p = np.array(points, float)
        self.axes.plot(p[:, 0], p[:, 1], color=colour, lw=wide / 25.4 * 72, zorder=over, solid_capstyle="round", solid_joinstyle="round", dash_capstyle="butt",
                       **(dict(linestyle=(0, [v / wide for v in dash])) if dash else {}))

    def arrow(self, tip, tail, colour=DARK, long=2.6):
        tip, tail = np.array(tip, float), np.array(tail, float)
        u = (tail - tip) / np.linalg.norm(tail - tip)
        v = np.array([-u[1], u[0]])
        self.axes.add_patch(plt.Polygon([tip, tip + long * (u + .16 * v), tip + long * (u - .16 * v)], color=colour, lw=0, zorder=4))

    def words(self, x, y, text, size=8, across="left", up="center", colour=DARK, turn=0, weight="normal", clear=False):
        self.count(text)
        self.axes.text(x, y, text, fontsize=size, ha=across, va=up, color=colour, rotation=turn, rotation_mode="anchor", fontweight=weight, zorder=6,
                       **(dict(bbox=dict(boxstyle="square,pad=0.12", fc="white", ec="none")) if clear else {}))

    def text(self, x, y, words, size=8.5, wide=None, colour=DARK, weight="normal"):
        self.count(words)
        if tongue == "en" or not wide:
            return super().text(x, y, words, size, wide, colour, weight)
        rows = [""]                                 # Chinese has no gaps to break at: after any sign, but no row begins with a comma or a full stop
        for bit in re.findall(r"\s*(?:[^\s⺀-￯]+|[（“]*[⺀-￯])[，。；：、）”]*", words):
            if rows[-1] and self.wide(rows[-1] + bit, size, weight) > wide:
                rows.append(bit.strip())
            else:
                rows[-1] = (rows[-1] + bit).lstrip()
        for row in rows:
            y = super().text(x, y, row, size, None, colour, weight)
        return y

    def count(self, text):
        if re.search(r"(?<![\^~])\{", str(text)):
            raise SystemExit(f"a place left open in the words: {text}")
        self.written.append(str(text))

    def size(self, a, b, off, text, colour=DARK, gap=.8, shift=0.0):
        """A size between two points, its line `off` to the left of the way from a to b. Short ones get their arrows from outside and the words beside."""
        a, b = np.array(a, float), np.array(b, float)
        long = np.linalg.norm(b - a)
        u = (b - a) / long
        n = np.array([u[1], -u[0]])
        p, q, s = a + off * n, b + off * n, math.copysign(1.0, off)
        for e, f in ((a, p), (b, q)):
            self.line(e + gap * s * n, f + 1.4 * s * n, colour=colour)
        wide, upright = self.wide(text, 8), abs(u[0]) < .3
        if long > (6.5 if upright else 8):
            self.line(p, q, colour=colour)
            self.arrow(p, q, colour), self.arrow(q, p, colour)
        else:
            self.line(p - 5 * u, q + 5 * u, colour=colour)
            self.arrow(p, p - 5 * u, colour), self.arrow(q, q + 5 * u, colour)
        m = (p + q) / 2 + shift * u
        if upright and long > wide + 2:
            self.words(m[0] - .8, m[1], text, across="center", up="bottom", turn=90, colour=colour, clear=True)
        elif upright:
            left = n[0] * s < 0
            self.words(m[0] + (-1.3 if left else 1.3), m[1], text, across="right" if left else "left", colour=colour, clear=True)
        elif long > wide + 1:
            self.words(m[0], m[1] - .7, text, across="center", up="bottom", colour=colour, clear=True)
        else:
            right = max(p[0], q[0])
            self.words(right + 6, m[1], text, colour=colour, clear=True)

    def leader(self, tip, at, text, size=8, colour=DARK, plain=False):
        """Words at a place of the sheet with a line to what they speak of. They stand on the far side of it."""
        tip, at = np.array(tip, float), np.array(at, float)
        left = at[0] < tip[0]
        knee = at + (2.0 if left else -2.0, 0)
        self.line(tip, knee, at, colour=colour)
        if not plain:
            self.arrow(tip, knee, colour)
        for k, row in enumerate(text.split("\n")):
            self.words(at[0] + (-1 if left else 1), at[1] + 3.9 * k, row, size, across="right" if left else "left", colour=colour, clear=True)

    def frame(self, x, y, cells, size=8, colour=DARK):
        """A tolerance frame, its left edge at x, its middle at y. Returns its right edge."""
        for c in cells:
            w = 6.5 if c == "place" else max(self.wide(SIGNS.get(c, c), size) + 2.4, 6)
            self.axes.add_patch(plt.Rectangle((x, y - 2.8), w, 5.6, fc="white", ec=colour, lw=THIN / 25.4 * 72, zorder=5))
            if c == "place":            # its sign, which the font does not have
                self.line(*[(x + w / 2 + 1.25 * math.cos(t), y + 1.25 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 40)], colour=colour, over=6)
                self.line((x + w / 2 - 2, y), (x + w / 2 + 2, y), colour=colour, over=6), self.line((x + w / 2, y - 2), (x + w / 2, y + 2), colour=colour, over=6)
            else:
                self.words(x + w / 2, y, SIGNS.get(c, c), size, across="center", colour=colour)
            x += w
        return x

    def datum(self, tip, way, letter):
        """The letter of a face that others are measured from, on its line. `way`: up, down, left or right of it."""
        u = np.array(dict(up=(0, -1), down=(0, 1), left=(-1, 0), right=(1, 0))[way], float)
        v, tip = np.array([-u[1], u[0]]), np.array(tip, float)
        self.axes.add_patch(plt.Polygon([tip + 2.8 * u, tip + 1.6 * v, tip - 1.6 * v], color=DARK, lw=0, zorder=5))             # its flat side on the face, its tip towards the letter (ISO 5459)
        self.line(tip + 2.8 * u, tip + 6 * u)
        self.frame(*(tip + 8.8 * u - (3, 0)), [letter])


def section(view, spec):
    """The part cut along a line of a view: what stands in the cut, and the lines seen behind it. x along the cut from its `through`, y the depth."""
    if spec["key"] not in view.part.seen:
        view.part.seen[spec["key"]] = section_(view, spec)
    return view.part.seen[spec["key"]]


def section_(view, spec):
    part, d = view.part, out_at(spec["angle"], 1.0)
    along = d[0] * view.x + d[1] * view.y
    start = view.zero + spec.get("through", [0, 0])[0] * view.x + spec.get("through", [0, 0])[1] * view.y
    eye, big = np.cross(along, -view.away), 1500.0
    half = solids.cut(part.shape, solids.block(start + eye * big / 2, np.column_stack([along, np.cross(eye, along), eye]), (big, big, big)))
    see = lambda q: np.column_stack([(q - start) @ along, (q - start) @ view.away])
    pieces = []
    for f in solids.faces(half):
        a = BRepAdaptor_Surface(f)
        if a.GetType() != KIND.GeomAbs_Plane:
            continue
        n, p = xyz(a.Plane().Axis().Direction()), xyz(a.Plane().Location())
        if abs(abs(n @ eye) - 1) > 1e-6 or abs((p - start) @ eye) > 1e-4:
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
    shift = (start - view.zero) @ along
    return pieces, [np.column_stack([l[:, 0] - shift, -l[:, 1]]) for l in view.lines(half, eye, along)]


def clipped(line, lo, hi):
    """The parts of a line inside a box."""
    out, now = [], []
    for a, b in zip(line, line[1:]):
        t0, t1 = 0.0, 1.0
        for k in range(2):
            d = b[k] - a[k]
            for bound, sign in ((lo[k], 1), (hi[k], -1)):
                q, r = sign * (a[k] - bound), sign * d
                if abs(r) < 1e-12:
                    if q < 0:
                        t0, t1 = 1.0, 0.0
                elif r > 0:
                    t0 = max(t0, -q / r)
                else:
                    t1 = min(t1, -q / r)
        if t0 < t1:
            p, q = a + t0 * (b - a), a + t1 * (b - a)
            if now and np.linalg.norm(now[-1] - p) < 1e-9:
                now.append(q)
            else:
                out, now = out + [now] * bool(now), [p, q]
    return out + [now] * bool(now)


def hatch(s, rings, to, wide=THICK):
    codes, every = [], []
    for ring in rings:
        q = np.array([to(p) for p in ring])
        every.append(np.vstack([q, q[:1]]))
        codes += [Path.MOVETO] + [Path.LINETO] * (len(q) - 1) + [Path.CLOSEPOLY]
    patch = PathPatch(Path(np.vstack(every), codes), fc="white", ec=DARK, lw=wide / 25.4 * 72, hatch="////", zorder=3)
    s.axes.add_patch(patch)


def labels(s, to, k, groups, lines):
    """The holes' marks, each beside its hole where the least lies in the way."""
    drawn = np.vstack([np.vstack([np.linspace(a, b, max(2, int(np.linalg.norm(b - a) / .7))) for a, b in zip(l, l[1:])]) for l in lines if len(l) > 1])
    holes = [(to(p), k * max(q[2] for q in g["pieces"]) / 2) for g in groups for p in g["spots"]]
    taken = []
    for g in groups:
        r = k * max(q[2] for q in g["pieces"]) / 2
        for i, p in enumerate(g["spots"]):
            text, c, best = f"{g['mark']}{i + 1}" if len(g["spots"]) > 1 else g["mark"], to(p), None
            w, h = s.wide(text, 6.5, "bold"), 2.4
            for ring in (.5, 1.6, 3.0):
                for t in range(0, 360, 30):
                    u = np.array([math.cos(math.radians(t)), math.sin(math.radians(t))])
                    m = c + u * (r + ring) + np.array([u[0] * w / 2, u[1] * h / 2])
                    lo, hi = m - (w / 2 + .2, h / 2 + .2), m + (w / 2 + .2, h / 2 + .2)
                    over = ((drawn > lo) & (drawn < hi)).all(1).sum() + 40 * sum((lo < b).all() and (hi > a).all() for a, b in taken) + 3 * ring
                    over += 25 * sum(np.linalg.norm(np.maximum(np.abs(m - q) - (w / 2, h / 2), 0)) < rr for q, rr in holes)
                    if best is None or over < best[0]:
                        best = over, m, lo, hi
            taken.append(best[2:])
            s.words(*best[1], text, 6.5, across="center", weight="bold", clear=best[0] > 4)


def stands(part, lines, tip, what, near=.15):
    """A sign that names a face has to touch one of its lines."""
    p = np.array(tip, float)
    for l in lines:
        a, d = l[:-1], np.diff(l, axis=0)
        k = np.clip(((p - a) * d).sum(1) / np.maximum((d * d).sum(1), 1e-12), 0, 1)
        if np.linalg.norm(a + k[:, None] * d - p, axis=1).min() < near:
            return
    part.stop(f"{what} at {tip} touches no line of the part")


def draw_view(s, view, spec, groups):
    k = spec.get("scale", 1.0)
    to = lambda p: np.array([spec["at"][0] + k * p[0], spec["at"][1] - k * p[1]])
    lines = view.lines()
    if "only" in spec:                                          # a part of it, enlarged
        x0, y0, x1, y1 = spec["only"]
        lines = [np.array(q) for l in lines for q in clipped(l, (x0, y0), (x1, y1))]
    view.drawn = [np.array(l) for l in lines]
    lines = [np.array([to(p) for p in l]) for l in lines]
    for l in lines:
        s.line(*l, wide=THICK, over=2)
    own = [g for g in groups if g["view"] is view]
    if s.lined:
        crossed(s, view, groups, to, k)
    for g in own:
        r, thread = min(q[2] for q in g["pieces"]) / 2, re.match(r"M(\d+)", g["says"])
        for p in g["spots"]:
            c = 1.2 if "spot" in g else max(r, .8) + .8 / k
            s.line(to(p - [c, 0]), to(p + [c, 0])), s.line(to(p - [0, c]), to(p + [0, c]))
            if thread and min(p_[0] for p_ in g["pieces"] if p_[2] == 2 * r) == g["pieces"][0][0]:             # three quarters of a circle, as wide as the thread
                s.line(*[to(p + out_at(t, int(thread[1]) / 2)) for t in np.linspace(-80, 170, 60)])
    if ("middle" in view.spec or "zero" in view.spec) and spec.get("cross", True):
        (l0, l1), (h0, h1) = (spec["only"][:2], spec["only"][2:]) if "only" in spec else (view.low, view.high)
        for a, b in [((max(l0, view.low[0]) - 3 / k, 0), (min(h0, view.high[0]) + 3 / k, 0)), ((0, max(l1, view.low[1]) - 3 / k), (0, min(h1, view.high[1]) + 3 / k))]:
            s.line(to(a), to(b), colour=GREY, dash=(5, .8, .8, .8))
    elif "middle" not in view.spec and "zero" not in view.spec and own:                             # the corner that places count from
        s.line(to(view.low - [4 / k, 0]), to(view.low + [4 / k, 0]), wide=.35), s.line(to(view.low - [0, 4 / k]), to(view.low + [0, 4 / k]), wide=.35)
    if own and not s.lined:
        labels(s, to, k, own, lines)
    for other in view.others:                                   # the views that look at this one's sides
        way = np.array([other.away @ view.x, other.away @ view.y])
        if abs(np.linalg.norm(way) - 1) < .01 and other.spec.get("arrow", view.first) and "only" not in spec:
            c, half = (view.low + view.high) / 2, (view.high - view.low) / 2
            tip = to(c - way * (np.abs(way) @ half)) - np.array([way[0], -way[1]]) * other.spec.get("stand", 3.0) + np.array([way[1], way[0]]) * other.spec.get("aside", 0.0)
            tail = tip - np.array([way[0], -way[1]]) * 8
            s.line(tip, tail, wide=.35), s.arrow(tip, tail, long=4.5)
            side = np.array([-way[1], -way[0]])
            s.words(*(tail + side * 3.4), other.key, 9, across="center", weight="bold")
    x, y = to(((view.low + view.high) / 2 * [1, 0] + [0, view.high[1]]) if "only" not in spec else ((x0 + x1) / 2, y1))
    title_at = spec.get("title_at", [x, y - spec.get("title_off", 8)])
    seen = f"{view.key}: " if lettered(view) else ""
    s.words(*title_at, f"{seen}{spec['title']}, {scale(k)}", 9, across="center", weight="bold")
    return to


def lettered(view):
    """Whether the sheet shows by an arrow with the view's letter from where it is seen."""
    return any(abs(np.hypot(view.away @ o.x, view.away @ o.y) - 1) < .01 and view.spec.get("arrow", o.first) for o in view.others)


def scale(k):
    return f"{number(k)}:1" if k >= 1 else f"1:{number(1 / k)}"


def draw_cut(s, view, spec, places):
    """A cut, or a part of one enlarged (`only`: from and to along it)."""
    k, part = spec.get("scale", 1.0), view.part
    to = (lambda p: np.array([spec["at"][0] + k * p[1], spec["at"][1] - k * p[0]])) if spec.get("turn") else lambda p: np.array([spec["at"][0] + k * p[0], spec["at"][1] + k * p[1]])
    pieces, behind = section(view, spec)
    if s.lined:
        pieces, behind = cut_short(s, pieces, behind, spec.get("only"), to)
    elif "only" in spec:
        (x0, x1), far = spec["only"], 1e4
        from shapely.geometry import Polygon, box as area
        cut = []
        for rings in pieces:
            shape = Polygon(rings[0], rings[1:]).buffer(0).intersection(area(x0, -far, x1, far))
            cut += [[np.array(q.exterior.coords)[:-1], *(np.array(i.coords)[:-1] for i in q.interiors)] for q in getattr(shape, "geoms", [shape]) if q.area > 1e-3]
        pieces, behind = cut, [np.array(q) for l in behind for q in clipped(l, (x0, -far), (x1, far))]
    for l in behind:
        if len(l) > 1:
            s.line(*[to(p) for p in l], over=2, wide=.35 if s.lined else THIN)
    for rings in () if s.lined else pieces:
        hatch(s, rings, to)
    if spec.get("axis", True) and "only" not in spec and "middle" in view.spec and np.linalg.norm(np.cross([*spec.get("through", [0, 0]), 0], [*out_at(spec["angle"], 1), 0])) < .01:
        z = -np.dot(spec.get("through", [0, 0]), out_at(spec["angle"], 1))
        s.line(to((z, -3 / k)), to((z, view.thick + 3 / k)), colour=GREY, dash=(5, .8, .8, .8))
    every = np.vstack([r for rings in pieces for r in rings] + behind)
    s.words(*spec.get("title_at", [to((np.mean([every[:, 0].min(), every[:, 0].max()]), 0))[0], to((0, every[:, 1].min()))[1] - spec.get("title_off", 8)]),
            f"{spec.get('title', spec['key'] + '–' + spec['key'])}, {scale(k)}", 9, across="center", weight="bold")
    if spec.get("line", True):                      # where it runs, in its view
        s_, where, kk = places[view.key]
        start, d, eye = np.array(spec.get("through", [0, 0]), float), out_at(spec["angle"], 1.0), out_at(spec["angle"] - 90, 1.0)
        reach = [np.dot(c - start, d) for c in ([view.low[0], view.low[1]], [view.low[0], view.high[1]], [view.high[0], view.low[1]], [view.high[0], view.high[1]])]
        for way, v in zip((-1, 1), spec.get("ends", [min(reach), max(reach)])):
            u = d * way
            q = start + d * v + u * 1.5 / kk
            s_.line(where(q), where(q + 6 * u / kk), wide=.7)
            tip = q + 5 * u / kk
            s_.line(where(tip), where(tip + 5 * eye / kk)), s_.arrow(where(tip + 5 * eye / kk), where(tip))
            s_.words(*where(tip + (8.4 * eye if s.lined else 2.4 * u + 5.5 * eye) / kk), spec["key"], 9, across="center", weight="bold")
    return to, [np.vstack([r, r[:1]]) for rings in pieces for r in rings] + [np.array(l) for l in behind if len(l) > 1]


def table(s, groups, x, y, wide):
    """The holes: what each kind is, and where each stands."""
    far = any(abs(p[1]) >= 100 for g in groups for p in g["spots"])                      # longer numbers, wider columns
    each, high, first, second = (33.5, 3.45, 17, 29.5) if far else (30.0, 3.45, 16, 27)
    many, tied = int(wide // each), None
    if any("ties" in g["rule"] for g in groups):
        many = int((wide - 6 - 43) // each)         # room for the frame beside them
    for i in range(min(many, max((len(g["spots"]) for g in groups), default=0))):
        s.words(x + 6 + each * i + first, y - 2.2, tell("right"), 6, across="right", colour=GREY), s.words(x + 6 + each * i + second, y - 2.2, tell("up"), 6, across="right", colour=GREY)
    for g in groups:
        n, r = len(g["spots"]), g["rule"]
        s.words(x + .5, y + high / 2, g["mark"], 8, weight="bold")
        head = f"{n} × " * (n > 1) + g["says"] + (tell("; on Ø{d}").format(d=number(g["round"], 1)) if g["round"] else "")
        if "ties" in r:                             # these rows are one pattern: one frame for all of them, and a line along them
            its = groups[groups.index(g):][:r["ties"]]
            tied = dict(rule=r, last=its[-1], top=y, many=sum(len(q["spots"]) for q in its))
        end = s.text(x + 6, y + .3, head, 7.5, wide - 8 - (44 if "frame" in r or tied else 0), weight="bold")
        if "frame" in r and not tied:
            blue = OPEN if r.get("open") else DARK
            s.words(s.frame(x + wide - 40, y + high / 2 + .5, r["frame"], 7, blue) + 1, y + high / 2 + .5, r.get("beside", ""), 6.5, colour=blue)
            end = max(end, y + 5.2)
        y = end + .4
        for i, p in enumerate(g["spots"]):
            a, b = x + 6 + each * (i % many), y + high * (i // many)
            s.words(a, b + high / 2, f"{g['mark']}{i + 1}" if n > 1 else g["mark"], 6.8, colour=GREY)
            s.words(a + first, b + high / 2, f"{p[0]:.2f}".replace("-0.00", "0.00").replace("-", "−"), 7, across="right")
            s.words(a + second, b + high / 2, f"{p[1]:.2f}".replace("-0.00", "0.00").replace("-", "−"), 7, across="right")
        y += high * math.ceil(n / many) + .6
        s.line((x, y), (x + wide, y), colour="#b9bfc8")
        if tied and g is tied["last"]:
            m, blue = (tied["top"] + y) / 2, OPEN if tied["rule"].get("open") else DARK
            s.line((x + wide - 41, tied["top"] + .8), (x + wide - 42.5, tied["top"] + .8), (x + wide - 42.5, y - .8), (x + wide - 41, y - .8), wide=.35, colour=blue)
            s.words(s.frame(x + wide - 40, m, tied["rule"]["frame"], 7, blue) + 1, m, tell("{n} as one").format(n=tied["many"]), 6.5, colour=blue, clear=True)
            tied = None
        y += .5
    return y


def draw(name):
    """The whole of it, in English and then in Chinese: every word is held against the part first, then it is drawn."""
    global tongue
    raw = jobs()[cam.slug(name)]
    part, sets, lacking[:] = Part(raw), [], []
    views = [View(part, v) for v in raw["view"]]
    if raw.get("lined"):
        groups, pages = lined(part, views)
        part.mark = mark(part, pages)
        return part, groups, pages
    for tongue in ("en", "zh"):
        part.job, part.named, part.said = told(copy.deepcopy(raw)), set(), []
        for v, spec in zip(views, part.job["view"]):
            v.spec = spec
        sets.append((*sheets(part, views), part.job))
    pages = [s for _, ones, _ in sets for s in ones]
    part.mark = mark(part, pages)
    for (groups, ones, part.job), tongue in zip(sets, ("en", "zh")):
        for i, s in enumerate(ones):
            title(s, part, i + 1, len(ones), views)
            for w in (w for w in s.axes.texts if w.get_text().strip()):
                (x0, y0), (x1, y1) = s.axes.transData.inverted().transform(w.get_window_extent(s.pen))
                if min(x0, y1) < 7 or x1 > A3[0] - 7 or y0 > A3[1] - 7:
                    part.stop(f"\"{w.get_text().splitlines()[0]}\" runs over the sheet's border")
    tongue = "en"
    if lacking:
        part.stop("no Chinese in CAD/drawings_zh.toml for\n" + "\n".join(json.dumps(w, ensure_ascii=False) for w in dict.fromkeys(lacking)))
    return part, sets[0][0], pages


def sheets(part, views):
    """Its sheets in the language that is drawn, but for the title block, which carries the mark of all of them."""
    job, by = part.job, {v.key: v for v in views}
    for v in views:
        v.others, v.first = [o for o in views if o is not v], v is views[0]
    groups = listed(part, views)
    with_letters(part, groups)
    for g in groups:
        for ask in (g["rule"], g["rule"].get("fit", {})):
            if "ask" in ask:
                tolerance(part, ask)
    signs = [d["letter"] for d in job.get("datum", [])] + [c["key"] for c in job.get("cut", []) if c.get("line", True)] + [v.key for v in views if lettered(v)]
    if twice := sorted({q for q in signs if signs.count(q) > 1 or q in [g["mark"] for g in groups]}):
        part.stop(f"{', '.join(twice)} stands for two things: a row of the table, a face, a cut or a view")
    pages = [Sheet() for _ in range(job.get("sheets", 1))]
    on = lambda spec: pages[spec.get("sheet", 1) - 1]
    places = {}
    for v in views:
        places[v.key] = (on(v.spec), draw_view(on(v.spec), v, v.spec, groups), v.spec.get("scale", 1.0))
    drawn = {v.key: v.drawn for v in views}
    for c in job.get("cut", []):
        s = on(c)
        to, drawn[c["key"]] = draw_cut(s, by[c["view"]], c, places)
        places[c["key"]] = (s, to, c.get("scale", 1.0))
    cuts = {c["key"]: c for c in job.get("cut", [])}
    for z in job.get("size", []):                       # between two places along x or y of a view, or along x or the depth of a cut
        s, to, k = places[z["on"]]
        ask = f" {tolerance(part, z)}" if "ask" in z else ""
        ask += ", Ra 1.6" * (z.get("ask", "")[:1] in ("H", "h") or z.get("smooth", False))
        colour, (a, b) = OPEN if z.get("open") else DARK, z["of"]
        if z["on"] in cuts:
            v = by[cuts[z["on"]]["view"]]
            if z["along"] == "deep":
                for q in (a, b):
                    if z.get("touch"):              # a face that slants: here it has this depth
                        stands(part, drawn[z["on"]], (z["at"], q), f"the size {a} to {b}", .01)
                    elif not z.get("free"):
                        v.take(f"a face {q} deep", lambda f: f["kind"] == "floor" and is_(f["deep"], q) or f["kind"] in ("round", "cone") and (is_(f["low"], q) or is_(f["high"], q)))
                ends = [(z["at"], a), (z["at"], b)]
            else:
                c = cuts[z["on"]]
                if z.get("text", "").startswith("Ø") and is_(a, -b) and "through" not in c:
                    v.take(f"Ø{b - a}", lambda f: f["kind"] == "round" and is_(2 * f["r"], b - a) and np.linalg.norm(f["at"]) < HIT)
                    z = z | dict(free=True)
                if c["angle"] in (0.0, 90.0) and not z.get("free"):     # along the view's own x or y: the faces there are named too
                    axis = 0 if c["angle"] == 90.0 else 1
                    for q in (a, b):
                        if abs(q) > HIT or not z.get("from_zero"):          # the zero is the view's own middle
                            v.take(f"{z['on']} {q}", v.at_line(axis, q + c.get("through", [0, 0])[axis]))
                ends = [(a, z["at"]), (b, z["at"])]
        else:
            v, axis = by[z["on"]], "xy".index(z["along"])
            for q in (a, b):
                if z.get("middles"):                    # between two middles: nothing is named by that, but something has to stand there
                    if not any(f["kind"] == "round" and is_(f["at"][axis], q) for f in v.faces):
                        part.stop(f"no round has its middle at {z['along']} {q}")
                elif abs(q) > HIT or not z.get("from_zero"):
                    v.take(f"{z['along']} {q}", v.at_line(axis, q))
            ends = [(a, z["at"]), (b, z["at"])] if axis == 0 else [(z["at"], a), (z["at"], b)]
        text = z.get("text", "({})" if z.get("supplied") else "{}").format(number(abs(b - a), z.get("places", 2))) + ask         # in brackets: the plate's own, no size to cut
        s.size(to(ends[0]), to(ends[1]), z["off"], text, colour, shift=z.get("shift", 0.0))
    for w in job.get("word", []):                       # words with a line to a place; what they name is measured
        s, to, k = places[w["on"]]
        v = by[cuts[w["on"]]["view"]] if w["on"] in cuts else by[w["on"]]
        found = measured(part, v, w.get("of", {}))
        if "ask" in w:
            found["ask"] = tolerance(part, w)
        text = w["text"].format_map(found)
        if tongue == "en" and w["on"] in cuts and " deep" in text and "from" not in text:
            raise SystemExit(f"{part.name}: \"{text}\" stands in a cut and does not say from which face the depth counts")
        if "tip" in w:
            if "rounds" in w.get("of", {}):
                stands(part, drawn[w["on"]], w["tip"], f"the arrow of \"{text.splitlines()[0]}\"")
            s.leader(to(w["tip"]), w["at"], text, colour=OPEN if w.get("open") else DARK)
        else:
            for i, row in enumerate(text.split("\n")):
                s.words(w["at"][0], w["at"][1] + 3.9 * i, row, colour=OPEN if w.get("open") else DARK)
    for q in job.get("ring", []):                       # a circle that several things end on or lie on
        s, to, k = places[q["on"]]
        s.line(*[to(out_at(t, q["d"] / 2)) for t in np.linspace(0, 360, 181)], colour=GREY, dash=q.get("dash", (4, 1.5)))
    for f in job.get("frame", []):
        s, to, k = places[f["on"]]
        tolerance(part, f)
        at = np.array(f["at"], float)
        end = s.frame(*at, f["cells"], colour=OPEN if f.get("open") else DARK)
        if "tip" not in f:                              # it hangs on the one beside it
            continue
        stands(part, drawn[f["on"]], f["tip"], f"the frame {' '.join(f['cells'])}")
        tip = to(f["tip"])
        near = np.array([np.clip(tip[0], at[0] + 1.5, end - 1.5), at[1] + math.copysign(2.8, tip[1] - at[1])]) if abs(tip[1] - at[1]) > 3 else np.array([at[0] if tip[0] < at[0] else end, at[1]])
        s.line(tip, near), s.arrow(tip, near)
        if "beside" in f:
            s.words(end + 1, at[1], f["beside"], 7, clear=True)
    for d in job.get("datum", []):
        s, to, k = places[d["on"]]
        stands(part, drawn[d["on"]], d["tip"], f"the sign {d['letter']}")
        s.datum(to(d["tip"]), d["way"], d["letter"])
    for b in job.get("ball", []):
        ball(places, by, cuts, part, b)
    unnamed(part, by[views[0].key])
    for t in job.get("table", [dict(at=[11, 214], wide=195)]):
        rows = [g for g in groups if g["view"].key in t.get("views", [v.key for v in views])]
        end = table(pages[t.get("sheet", 1) - 1], rows, *t["at"], t["wide"])
        if end > A3[1] - 8:
            part.stop(f"a table runs {end - A3[1] + 8:.1f} mm too far down")
    notes(pages, part, views, groups)
    if "whole" in job:
        whole(on(job["whole"]), by, job["whole"])
    return groups, pages


def unnamed(part, view):
    """Stops where a face of the part has neither a word nor a size."""
    left, meant = [f for i, f in enumerate(view.faces) if i not in part.named], part.job.get("rest", 0)
    if len(left) != meant:
        kinds = ", ".join(f"{f['kind']} {number(f['low'])} to {number(f['high'])} deep" + (f" Ø{number(2 * f['r'])}" if "r" in f else "") + (f" at {f['at'].round(2)}" if "at" in f else f" {np.round(f['box'], 1).tolist()}") for f in left[:40])
        part.stop(f"{len(left)} faces that no word of CAD/drawings.toml names, {meant} meant: {kinds}")


def whole(s, by, w):
    """The whole part at a slant."""
    v, (a, b) = by[w["view"]], w.get("turn", [.45, -.5])
    eye = -v.away * .75 + v.x * a + v.y * b
    for l in v.lines(None, eye, np.cross(v.y, eye)):
        s.line(*[(w["at"][0] + w["scale"] * p[0], w["at"][1] - w["scale"] * p[1]) for p in l], over=2)


def ball(places, by, cuts, part, b):
    """A ball laid into a cone, by which its depth is measured."""
    s, to, k = places[b["on"]]
    v = by[cuts[b["on"]]["view"]]
    cone = next(f for f in v.faces if f["kind"] == "cone" and is_(f["wide"], b["cone"]))
    r, x = b["d"] / 2, b["x"]
    middle = cone["tip"] - r / math.sin(math.radians(cone["half"]))
    below, ask = middle - r, tolerance(part, b)
    s.line(*[to((x + r * math.cos(t), middle + r * math.sin(t))) for t in np.linspace(0, 2 * math.pi, 90)], dash=(2, 1), colour=GREY)
    s.line(to((x, -2)), to((x, v.thick + .6)), colour=GREY, dash=(5, .8, .8, .8))
    s.line(to((x - 9.5, 0)), to((x + 8.5, 0)), colour=GREY, dash=(2, 1))
    s.size(to((x, 0)), to((x, below)), b["off"], "")
    s.words(b["at"][0], b["at"][1], b["text"].format(below=number(below), ask=ask, d=f"{b['d']:.2f}"), clear=True)
    s.words(b["at"][0], b["at"][1] - 3.9, b["from"].format(below=number(below), ask=ask))
    part.job["_ball"] = f"{number(below)} {ask}"


def notes(pages, part, views, groups):
    job = part.job
    at = job.get("notes_at", dict(at=[222, 196], wide=184))
    s, (x, y), wide = pages[at.get("sheet", 1) - 1], at["at"], at["wide"]
    zeros = {v.spec["is"] if "is" in v.spec else tell("the middle of Ø{d}").format(d=number(v.spec["middle"])) if "middle" in v.spec else v.spec["zero"]["is"] if "zero" in v.spec else tell("the left and lower edge") for v in views if any(g["view"] is v for g in groups)}
    tied = max((len(g["rule"]["frame"]) for g in groups if "ties" in g["rule"]), default=0)            # its sign, its value, its letters
    threads, closed = (any(re.match(r"M\d", g["says"]) for g in some) for some in (groups, [g for g in groups if g["closed"]]))
    rows = [tell("The shape is {file}, threads there at core size." if threads else "The shape is {file}.").format(file=part.file.name) + " " +
            tell("This sheet says what has to be hit; what has no size here is as the file has it. Sizes in mm; without a tolerance: ISO 2768-m (±0.1 up to 6, ±0.2 up to 30, ±0.3 up to 120, ±0.5 up to 400)."),
            *([tell("The holes' places count from {zero}, to the right and up as their view shows it.").format(zero=min(zeros) if len(zeros) == 1 else tell("the cross in their view"))] if groups else []),
            tell("A hole's depths count from its own mouth; every other depth in words from the face nearest the eye in that view."),
            *([tell("In a closed hole the thread is full as deep as it says; below that the core may stay plain.")] if closed else []),
            *([" ".join(tell("{letter}: {what}.").format(letter=d["letter"], what=d["is"]) for d in job["datum"] if "is" in d)] if any("is" in d for d in job.get("datum", [])) else []),
            *([tell({2: "Rows with one frame are one pattern: the value holds between all their places.", 3: "Rows with one frame are one pattern: the value holds between all their places, and from the pattern as a whole to the letter.",
                  4: "Rows with one frame are one pattern: the value holds between all their places, and from the pattern as a whole to the letters."}[tied])] if tied else []),
            *(n.format(ball=job.get("_ball", "")) for n in job.get("notes", [])),
            job.get("edges", tell("Every edge broken 0.2 to 0.5; corners where three faces meet blunted to R1 by hand.")),
            (tell("Threads 6H.") + " " if threads else "") + tell("Cut faces Ra 3.2, finer where it says so.") + " " + job.get("surface", tell("Bare metal as machined, no coating, no blasting. Delivered clean and free of oil."))]
    for i, n in enumerate(rows):
        s.words(x, y + .2, f"{i + 1}", 7.5, up="top", weight="bold")
        y = s.text(x + 5, y, n, 7.5, wide) + .7
    if "waits" in job:
        y = s.text(x + 5, y + .4, tell("Waits: {what}.").format(what=job["waits"]), 7.5, wide, weight="bold")
    if part.said:
        y = s.text(x + 5, y + .4, tell("Blue: proposed, not decided yet."), 7.5, wide, OPEN, "bold")
    if y > at.get("until", 255):
        part.stop(f"the notes run {y - at.get('until', 255):.1f} mm too far down")


def title(s, part, page, pages, views):
    x, y, w, h = 220.0, 256.0, A3[0] - 7 - 220.0, A3[1] - 7 - 256.0
    s.axes.add_patch(plt.Rectangle((x, y), w, h, fc="white", ec=DARK, lw=THICK / 25.4 * 72, zorder=1))
    for a, b in [((x + 78, y), (x + 78, y + h)), ((x + 146, y), (x + 146, y + h)), ((x, y + 17), (x + w, y + 17))]:
        s.line(a, b)
    s.words(x + 3, y + 6, tell(called(part.name)), 15, weight="bold")
    s.words(x + 3, y + 13, f"{sheet.line_of(part.name)['sku']}   ·   OpenMechArm", 8, colour=GREY)
    s.words(x + 81, y + 3.5, tell("Material"), 6.5, colour=GREY)
    s.text(x + 81, y + 5.4, part.job.get("metal", "EN AW-6061-T651"), 9, weight="bold")
    s.text(x + 81, y + 10, part.job["from"], 6.5, 63)
    s.words(x + 149, y + 3.5, tell("Sheet"), 6.5, colour=GREY)
    s.text(x + 149, y + 5.4, tell("A3, {page} of {pages}").format(page=page, pages=pages), 9)
    s.words(x + 149, y + 11.2, tell("scale {scale}").format(scale=scale(views[0].spec.get("scale", 1.0))), 7.5)
    s.words(x + 149, y + 14.6, f"中文见第 {pages + page} 页" if tongue == "en" else f"English: page {page}", 6.5, colour=GREY)
    s.words(x + 3, y + 20.5, tell("File"), 6.5, colour=GREY)
    s.words(x + 3, y + 25, part.file.name, 8.5)
    s.words(x + 3, y + 28.5, tell("its fingerprint {mark}").format(mark=hashlib.sha256(part.file.read_bytes()).hexdigest()[:12]), 6.5, colour=GREY)
    s.words(x + 3, y + 31.8, tell("the part as drawn on {day}").format(day=dated(sheet.drawn_on(part.name))), 6.5, colour=GREY)
    read, accepted = was_read(part.name, part.mark), said_of(part.name, part.mark, "accepted")
    s.words(x + 81, y + 20.5, tell("State"), 6.5, colour=GREY)
    if accepted and not read:
        state, at = (tell("Accepted by the coordinator"), tell("a second reader's yes; what changed since,"), tell("gone over by the coordinator")), (24.2, 27.3, 29.8, 32.3)
    else:
        state, at = (tell("Gone over by a second reader"), dated(day(read))) if read else (tell("Not for a shop yet"), tell("no second reader has gone over it")), (25, 28.5, 31.8)
    for i, (line, low) in enumerate(zip((*state, tell("this sheet's mark {mark}").format(mark=part.mark)), at)):
        s.words(x + 81, y + low, line, 6.5 if i else 8.5, **(dict(colour=GREY) if i else dict(weight="bold")))
    s.words(x + 149, y + 20.5, tell("First angle"), 6.5, colour=GREY)
    a, m = x + 153, y + 27             # the sign for it: a cone from the side, and to its right as seen from the left
    s.line((a, m - 2), (a + 8, m - 3.4), (a + 8, m + 3.4), (a, m + 2), (a, m - 2))
    for r in (2.0, 3.4):
        s.line(*[(a + 16 + r * math.cos(t), m + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 50)])
    s.line((a - 1.5, m), (a + 21, m), colour=GREY, dash=(3, .8, .8, .8))


def dated(words):
    """A day, or that there is none yet, in the language that is drawn."""
    try:
        d = datetime.strptime(words, "%d %B %Y")
    except ValueError:
        return tell(words)
    return words if tongue == "en" else f"{d.year} 年 {d.month} 月 {d.day} 日"


def called(name):
    turned = tomllib.loads((solids.CAD / "turning.toml").read_text(encoding="utf-8")).values()
    name = next((p["called"] for p in turned if p["name"] == name and "called" in p), name).replace("holder ", "tool holder, ")
    return name[0].upper() + name[1:]


# ------------------------------------------------------------------ a sheet with dimension lines, as a shop takes it

PITCH = {"M3": "0.5", "M4": "0.7", "M5": "0.8", "M6": "1", "M8": "1.25"}
THRU = "THRU 通"
looking = False                     # only for a look: what runs into each other is told, and does not stop it


class Lined(Sheet):
    """Each size stands on its line, and what a hole is at the end of a line to it (skill design-for-cnc, "The 2D drawing"). Its few words are in both languages at once.
    In its words ^{+0.1|0} is a tolerance, one over the other, and ~{Ra 1.6} the sign for a cut face with its roughness."""

    lined = True

    def __init__(self):
        super().__init__()
        self.boxes, self.thick = [], []             # where its words stand, and the part's own lines: none may run into another

    def line(self, *points, wide=THIN, **how):
        super().line(*points, wide=wide, **how)
        if wide > .3 and len(points) > 1:
            self.thick.append(np.array(points, float))

    def bits(self, text, size, weight="normal"):
        """A row of words in pieces: what each is, its words, and how long."""
        out = []
        for q in re.split(r"(\^\{[^}]*\}|~\{[^}]*\})", text):
            if q.startswith("^{"):
                both = q[2:-1].split("|")
                out.append(("limits", both, max(self.wide(w, .74 * size) for w in both)))
            elif q.startswith("~{"):
                out.append(("rough", q[2:-1], .52 * size + self.wide(q[2:-1], .9 * size)))
            elif q.strip():
                out.append(("words", q.strip(), self.wide(q.strip(), size, weight)))
        return out, sum(q[2] for q in out) + 1.1 * (len(out) - 1)

    def long(self, text, size=9):
        return self.bits(text, size)[1]

    def put(self, x, y, text, size=9, across="left", turn=0.0, exact=False, clear=True, weight="normal", colour=DARK):
        """A row of words, `y` its middle, turned against the clock. `exact`: in a box, as a place that is held by a tolerance in a frame."""
        self.count(text)
        t = math.radians(turn)
        u, up = np.array([math.cos(t), -math.sin(t)]), np.array([-math.sin(t), -math.cos(t)])
        high, (bits, long) = size * .257, self.bits(text, size, weight)
        at = np.array([x, y], float) - u * long * dict(left=0, center=.5, right=1)[across]
        half = high * (.5 if all(q[0] == "words" for q in bits) else .95) + (.9 if exact else .45)
        side = 1.0 if exact else .5
        ring = np.array([at - side * u - half * up, at + (long + side) * u - half * up, at + (long + side) * u + half * up, at - side * u + half * up])
        if clear or exact:
            self.axes.add_patch(plt.Polygon(ring, fc="white", ec=DARK if exact else "none", lw=THIN / 25.4 * 72 if exact else 0, zorder=5))
        self.boxes.append((text, ring))
        say = lambda p, words, size, weight="normal": self.axes.text(*p, words, fontsize=size, ha="left", va="baseline", rotation=turn, rotation_mode="anchor", color=colour, fontweight=weight, zorder=6)
        for kind, words, w in bits:
            if kind == "words":
                say(at - .5 * high * up, words, size, weight)
            elif kind == "limits":
                say(at + .12 * high * up, words[0], .74 * size), say(at - .9 * high * up, words[1], .74 * size)
            else:
                foot, h = at + .16 * size * u - .5 * high * up, .32 * size
                self.axes.plot(*zip(foot + .5 * h * (-.58 * u + up), foot, foot + h * (.58 * u + up)), color=DARK, lw=THIN / 25.4 * 72, zorder=6)
                self.axes.plot(*zip(foot + .5 * h * (-.58 * u + up), foot + .5 * h * (.58 * u + up)), color=DARK, lw=THIN / 25.4 * 72, zorder=6)
                say(at + .52 * size * u - .5 * high * up, words, .9 * size)
            at = at + (w + 1.1) * u
        return long

    def words(self, x, y, text, size=8, across="left", up="center", colour=DARK, turn=0, weight="normal", clear=False):
        self.put(x, y, text, size, across, turn, clear=clear, weight=weight, colour=colour)

    def size(self, a, b, off, text, exact=False, shift=0.0, out=1):
        """A size between two points, its line `off` to the left of the way from a to b. Its words stand over the line and turn with it; where they have no room, on the line drawn out past b, or with out = -1 past a."""
        a, b = np.array(a, float), np.array(b, float)
        long, wide = np.linalg.norm(b - a), self.long(text) + 1.2
        u = (b - a) / long
        n = np.array([u[1], -u[0]])
        p, q, s = a + off * n, b + off * n, math.copysign(1.0, off)
        if abs(off) > 1:
            for e, f in ((a, p), (b, q)):
                self.line(e + .8 * s * n, f + 1.4 * s * n)
        turn = (math.degrees(math.atan2(-u[1], u[0])) + 89.99) % 180 - 89.99
        up = np.array([-math.sin(math.radians(turn)), -math.cos(math.radians(turn))]) * (2.35 if exact else 2.55 if "^{" in text else 1.75)
        fits, tight = long > wide + .6, long < (7.5 if long > wide + .6 else 6.4)
        ends = [p - 5 * u * tight, q + 5 * u * tight]
        at = (p + q) / 2 + shift * u
        if not fits:
            tail = wide + 4.0
            ends[out > 0] = q + tail * u if out > 0 else p - tail * u
            at = (q + (tail - wide / 2) * u if out > 0 else p - (tail - wide / 2) * u)
        self.line(*ends)
        for tip, way in ((p, -u), (q, u)):
            self.arrow(tip, tip + (way if tight else -way))
        self.put(*(at + up), text, across="center", turn=turn, exact=exact, clear=False)

    def angle(self, c, r, t0, t1, text, exact=False, shift=0.0, times=""):
        """An angle about c between two ways, in degrees from up, clockwise. `times`: how often it comes, before its box. Words shifted past its end have the arc drawn on under it."""
        at = lambda t, far=0.0: np.array(c, float) + (r + far) * np.array([math.sin(math.radians(t)), -math.cos(math.radians(t))])
        one = math.degrees(1 / r)                   # so many degrees for a mm along it
        small = abs(t1 - t0) / one < 7
        way = math.copysign(1.0, t1 - t0) * one
        ends = (t0 - 5 * way, t1 + 5 * way) if small else (t0, t1)
        self.line(*[at(t) for t in np.linspace(*ends, 40)])
        for t, w in ((t0, 1), (t1, -1)):
            self.arrow(at(t), at(t + (-w if small else w) * 2.6 * way))
        m = (t0 + t1) / 2 + shift * one
        turn, mid = (-m + 89.99) % 180 - 89.99, at(m, 2.6 if exact else 1.9)
        if times:
            u, before, after = np.array([math.cos(math.radians(turn)), -math.sin(math.radians(turn))]), self.long(times), self.long(text)
            self.put(*(mid - u * (after / 2 + 1.0)), times, across="center", turn=turn, clear=False)
            mid = mid + u * (before / 2 + 1.0)
        wide = self.long(text) + 2 * exact + (self.long(times) + 2.0 if times else 0)
        if abs(m - (t0 + t1) / 2) > abs(t1 - t0) / 2:
            self.line(*[at(t) for t in np.linspace(t1 if (m - t1) * way > 0 else t0, m + math.copysign(wide / 2, shift) * one, 40)])
        self.put(*mid, text, across="center", turn=turn, exact=exact, clear=False)

    def leader(self, tip, at, rows, r=0.0, frame=(), **_):
        """Words at a place of the sheet with a line to what they speak of, or to the rim of a round of this radius. Returns their left edge and where the next row would stand."""
        tip, at, rows = np.array(tip, float), np.array(at, float), rows.split("\n") if isinstance(rows, str) else rows
        left = at[0] < tip[0]
        knee = at + (2.5 if left else -2.5, 0)
        tip = tip + r * (knee - tip) / np.linalg.norm(knee - tip)
        self.line(tip, knee, at), self.arrow(tip, knee)
        wide = max(self.long(q) for q in rows)
        x, y = at[0] - .8 - wide if left else at[0] + .8, at[1]
        for q in rows:
            self.put(at[0] - .8 if left else x, y, q, across="right" if left else "left")
            y += 5.0 if "^{" in q else 4.5
        if frame:
            self.frame(x, y + .9, frame)
        return x, y

    def frame(self, x, y, cells, size=8, colour=DARK):
        before = len(self.boxes)
        end = super().frame(x, y, cells, size, colour)
        self.boxes[before:] = [(" ".join(cells), np.array([(x, y - 2.8), (end, y - 2.8), (end, y + 2.8), (x, y + 2.8)]))]
        return end

    def run(self, ends, values, row, upright, exact):
        """Running sizes, all from one zero: from each place a line to its number, which stands at `row`; those too close to each other step aside. `upright`: the numbers stand beside each other, else one over the other."""
        i, j = (0, 1) if upright else (1, 0)
        order = np.argsort([e[i] for e in ends])
        gap = np.cumsum([0.0] + [(4.9 if exact[a] or exact[b] else 3.9) for a, b in zip(order, order[1:])])
        blocks = []                                 # the least shifts that leave every number its room
        for v in [ends[q][i] - g for q, g in zip(order, gap)]:
            blocks.append([v, 1])
            while len(blocks) > 1 and blocks[-2][0] > blocks[-1][0]:
                (a, m), (b, n) = blocks[-2:]
                blocks[-2:] = [[(a * m + b * n) / (m + n), m + n]]
        places = np.concatenate([[v] * n for v, n in blocks]) + gap
        for q, at in zip(order, places):
            s = math.copysign(1.0, row - ends[q][j])
            p = [np.array(ends[q], float) for _ in range(4)]
            p[1][j], p[2][j], p[3][j] = row - 5.5 * s, row - 1.8 * s, row - .9 * s
            p[2][i] = p[3][i] = at
            self.line(*p)
            here = np.array([at, row + .4 * s] if upright else [row + .4 * s, at])
            self.put(*here, number(abs(values[q])), across=("left" if s < 0 else "right") if upright else ("left" if s > 0 else "right"), turn=90 if upright else 0, exact=exact[q])

    def tangled(self):
        """What runs into what on it."""
        from shapely.geometry import LineString, Polygon
        areas, out = [(t, Polygon(r).buffer(-.35)) for t, r in self.boxes if t], []
        for i, (t, a) in enumerate(areas):
            out += [f"\"{t}\" and \"{w}\"" for w, b in areas[:i] if a.intersects(b)]
            if any(LineString(l).intersects(a) for l in self.thick):
                out.append(f"\"{t}\" and a line of the part")
            (x0, y0, x1, y1) = a.bounds
            if x0 < 8 or y0 < 8 or x1 > A3[0] - 8 or y1 > A3[1] - 8:
                out.append(f"\"{t}\" and the sheet's border")
        return out


def limits(ask):
    """A tolerance as it stands behind its size: 4.00 to 4.10 is what 4 may be off, as the part is drawn with the smaller of the two."""
    if " to " in ask:
        low, high = (float(q) for q in ask.split(" to "))
        ask = f"+{number(high - low)} / 0"
    return "^{" + "|".join(q.strip().replace("-", "−") for q in ask.split("/")) + "}" if "/" in ask else " " + ask


def crossed(s, view, groups, to, k):
    """A cross in every hole that goes through the part, in each view along it, and the thread's arc on the side where it begins."""
    for g in groups:
        if g["view"] is view or g["closed"] or "spot" in g or abs(abs(g["view"].away @ view.away) - 1) > 1e-3 or "only" in view.spec:
            continue
        for p in seen_from(g, view):
            c = g["pieces"][-1][2] / 2 + .8 / k
            s.line(to(p - [c, 0]), to(p + [c, 0])), s.line(to(p - [0, c]), to(p + [0, c]))
            if thread := cam.TAP.get(g["pieces"][-1][2]):
                s.line(*[to(p + out_at(t, int(thread[1:]) / 2)) for t in np.linspace(-80, 170, 60)])


def seen_from(g, view):
    """The places of a kind of hole as another view has them."""
    v = g["view"]
    return [view.flat(v.zero + p[0] * v.x + p[1] * v.y)[:2] for p in g["spots"]]


def cut_short(s, pieces, behind, only, to):
    """The faces of a cut, hatched, with their edges. Where just a part of it is shown (`only`: from, to along it, and from, to in depth) none is drawn along the line where it stops."""
    from shapely.geometry import Polygon, box as area
    lo, hi = np.array([-1e4, -1e4]), np.array([1e4, 1e4])
    if only:
        lo[:len(only) // 2], hi[:len(only) // 2] = only[::2], only[1::2]
    cut, room = [], area(*lo, *hi)
    for rings in pieces:
        shape = Polygon(rings[0], rings[1:]).buffer(0).intersection(room)
        for q in getattr(shape, "geoms", [shape]):
            if q.area > 1e-3:
                cut.append([np.array(q.exterior.coords)[:-1], *(np.array(i.coords)[:-1] for i in q.interiors)])
                hatch(s, cut[-1], to, 0)
        for r in rings:
            for l in clipped(np.vstack([r, r[:1]]), lo, hi):
                s.line(*[to(p) for p in l], wide=THICK)
    return cut, [np.array(q) for l in behind for q in clipped(l, lo, hi)]


def rows_of(g, n):
    """What a hole is, as a shop writes it, for n of its kind: dict(main = the thread and the hole drilled for it, or the hole, before = what lies before it, after = what is on its far side)."""
    p, rule = [dict(top=a, end=b, d=d) for a, b, d in g["pieces"]], g["rule"]
    here, there = (next((c for c in g["cones"] if is_(c[k], q)), None) for k, q in (("high", p[0]["top"]), ("low", p[-1]["end"])))
    if here:
        p[0]["top"] = here["low"]           # depths count from the face, not from the foot of a bevel
    mouth = lambda c: [f"mouth 孔口 {number(c['high'] - c['low'])}×{number(c['half'], 1)}°"] if c else []
    i = min(range(len(p)), key=lambda q: p[q]["d"])
    small, top, many = p[i], p[0]["top"], f"{n} × " if n > 1 else ""
    if p[i + 1:]:
        raise SystemExit(f"CAD/drawing.py: a hole that is wider on its far side has no words yet on a sheet with lines, Ø{small['d']}")
    wide, at = p[-1]["d"], g["spots"][0]
    floor = not g["closed"] and any(f["kind"] == "floor" and f["seen"] and is_(f["deep"], p[-1]["end"]) and (f["box"][1] - f["box"][0]).max() < wide + HIT and np.abs((f["box"][0] + f["box"][1]) / 2 - at).max() < wide / 2
                                    for f in g["view"].faces)               # it has a floor, in which something opens from the other side: no through hole
    flat = " flat 平底" * bool(rule.get("flat") or floor)
    down = f"↧{number(small['end'] - top)}{flat}" if g["closed"] or floor else THRU
    if "depth" in rule:                     # another size rules, and stands there
        down = f"{flat.strip()} ({rule['depth']})"
    thread = cam.TAP.get(small["d"])
    if thread:
        full = f"↧{number(max(small['end'] - PLAIN * float(thread[1:]), g['tip']) - top, 1)}" if g["closed"] else THRU
        main = [f"{many}{thread}×{PITCH[thread]} {full}", f"Ø{number(small['d'])} {down}"]
    else:
        main = [f"{many}Ø{number(small['d'])}{limits(rule['fit']['ask']) if 'fit' in rule else ''} {down}"]
    return dict(main=main, before=[f"{'' if thread else '⌴ '}Ø{number(q['d'])} ↧{number(q['end'] - top)}" for q in p[:i]] + mouth(here), after=mouth(there))


class Said:
    """What the sizes of all views together say, so that no place is said twice: two sizes for one place are two tolerances for it."""

    def __init__(self, part):
        self.part, self.planes, self.holes = part, {}, {}

    def along(self, v, way, d):
        """A place `d` along x, y or deep of a view as (which of the part's own three ways, where), or None at a slant."""
        u = dict(x=v.x, y=v.y, deep=v.away)[way]
        i = int(np.argmax(np.abs(u)))
        if abs(abs(u[i]) - 1) > 1e-6:
            return None
        return i, round(float(v.zero[i] + d * u[i]), 2)

    def root(self, q):
        while self.planes.setdefault(q, q) != q:
            q = self.planes[q]
        return q

    def size(self, v, way, a, b, name):
        """From face to face. Where sizes lead from the one to the other already, this one is too much, or stands in brackets."""
        a, b = self.along(v, way, a), self.along(v, way, b)
        if a and b:
            if self.root(a) == self.root(b):
                self.part.stop(f"{name}: other sizes give that place already, and a place stands once (`sum` puts a size in brackets)")
            self.planes[self.root(a)] = self.root(b)

    def hole(self, v, way, which, name):
        """Where holes are: by their middles, or by a wall beside them."""
        if at := self.along(v, way, 0.0):
            other = self.holes.setdefault((at[0], frozenset(which)), name)
            if other != name:
                self.part.stop(f"{name} and {other} place the same holes, and a place stands once")


def lined(part, views):
    """The sheets of a part that is drawn with dimension lines. It stops where a hole has no line with its data, where no size says where it is, and where two do."""
    job, by = part.job, {v.key: v for v in views}
    for v in views:
        v.others, v.first = [o for o in views if o is not v], v is views[0]
    groups, pages = listed(part, views), [Lined() for _ in range(job.get("sheets", 1))]
    on, places, cuts = lambda spec: pages[spec.get("sheet", 1) - 1], {}, {c["key"]: c for c in job.get("cut", [])}
    for v in views:
        places[v.key] = (on(v.spec), draw_view(on(v.spec), v, v.spec, groups), v.spec.get("scale", 1.0))
    drawn = {v.key: v.drawn for v in views}
    for c in cuts.values():
        to, drawn[c["key"]] = draw_cut(on(c), by[c["view"]], c, places)
        places[c["key"]] = (on(c), to, c.get("scale", 1.0))
    held = {v.key: {0: {}, 1: {}} for v in views}       # the places that have a size, along x and along y of each view
    rings = {v.key: [] for v in views}
    middles = {v.key: [(p, g) for g in groups if abs(abs(g["view"].away @ v.away) - 1) < 1e-3 for p in seen_from(g, v)] for v in views}
    said, known = Said(part), lambda v, p, g: (id(g), int(np.argmin([np.linalg.norm(q - p) for q in seen_from(g, v)])))

    for q in job.get("centre", []):
        s, to, k = places[q["on"]]
        s.line(*[to(p) for p in q["of"]], colour=GREY, dash=(5, .8, .8, .8))
    for q in job.get("detail", []):                     # what another view shows enlarged
        s, to, k = places[q["on"]]
        s.line(*[to(np.array(q["about"]) + out_at(t, q["r"])) for t in np.linspace(0, 360, 60)])
        s.put(*to(q["at"]), q["view"], across="center", weight="bold")
    for z in job.get("size", []):
        s, to, k = places[z["on"]]
        (a, b), cut = z["of"], cuts.get(z["on"])
        v = by[cut["view"]] if cut else by[z["on"]]
        if cut:
            ends = [(z["at"], a), (z["at"], b)] if z["along"] == "deep" else [(a, z["at"]), (b, z["at"])]
            axis = {0.0: 1, 90.0: 0}.get(cut["angle"])
            for q, e in zip((a, b), ends):
                if z.get("middle") == q:                # not a face, but the axis of a round that another view looks along
                    o = by[z["of_view"]]
                    if not any("at" in f and is_(v.flat(o.zero + f["at"][0] * o.x + f["at"][1] * o.y)[2], q) for f in o.faces):
                        part.stop(f"{z['on']}: no axis at {q}")
                elif z["along"] == "deep" and not z.get("free"):
                    v.take(f"a face {q} deep", lambda f: f["kind"] == "floor" and is_(f["deep"], q) or f["kind"] in ("round", "cone") and (is_(f["low"], q) or is_(f["high"], q)))
                elif abs(q) > HIT or z["along"] == "deep":
                    if not z.get("free"):
                        v.take(f"{z['on']} {q}", v.at_line(axis, q + cut.get("through", [0, 0])[axis]))
                    stands(part, drawn[z["on"]], e, f"the size {a} to {b}", .02)
        else:
            axis = "xy".index(z["along"])
            ends = [(a, z["at"]), (b, z["at"])] if axis == 0 else [(z["at"], a), (z["at"], b)]
            for q in (a, b):
                if abs(q) > HIT or not z.get("from_zero"):
                    v.take(f"{z['along']} {q}", v.at_line(axis, q))
        name = f"{z['on']}, {z['along']} {number(a)} to {number(b)}"
        if not z.get("sum") and (z["along"] == "deep" or not cut or axis is not None):
            off = cut.get("through", [0, 0])[axis] if cut and z["along"] != "deep" else 0
            way = z["along"] if z["along"] == "deep" or not cut else "xy"[axis]
            said.size(v, way, a + off, b + off, name)
            if cut and z["along"] != "deep":            # a wall that ends at a hole places the hole
                for p, g in middles[v.key]:
                    r = (g["pieces"][0][2] if g["view"] is v else g["pieces"][-1][2]) / 2
                    if abs(p[1 - axis] - cut.get("through", [0, 0])[1 - axis]) < r and any(is_(abs(p[axis] - q - off), r) for q in (a, b)):
                        held[v.key][axis][float(p[axis])] = True
                        said.hole(v, "xy"[axis], [known(v, p, g)], name)
        if z.get("least", 0) > abs(b - a) or z.get("least") and z["ask"] != f"{z['least']}":
            part.stop(f"{z['on']}: {number(abs(b - a))} is less than {z['least']}, or that is not what is asked")
        text = z.get("text", "({})" if z.get("sum") else "{}").format(number(abs(b - a)), least=z.get("least")) + (limits(tolerance(part, z)) if "ask" in z and "least" not in z else "") + " ~{Ra 1.6}" * z.get("smooth", False)
        s.size(to(ends[0]), to(ends[1]), z["off"], text, shift=z.get("shift", 0.0), out=z.get("out", 1))
        for e, near in zip(ends, z.get("reach", ())):   # a round that is so wide or high elsewhere than beside the line: from there on
            if near != z["at"]:
                p, q = np.array(to([e[0], near] if z["along"] == "x" else [near, e[1]]), float), np.array(to(e), float)
                s.line(p, q + .9 * (q - p) / np.linalg.norm(q - p))

    for q in job.get("run", []):                        # running sizes from the middle: of holes, and of edges
        s, to, k = places[q["on"]]
        v, axis, ends, values, exact = by[q["on"]], "xy".index(q["along"]), [], [], []
        far = np.sign((q["numbers"] - to((0, 0))[1 - axis]) * (1 if axis else -1))              # the side of the view on which its numbers stand
        for d in (0.0, *q.get("holes", []), *q.get("edges", []), *q.get("corners", [])):
            if d in q.get("holes", []):
                here = [(p, g) for p, g in middles[q["on"]] if is_(p[axis], d)]
                if not here:
                    part.stop(f"{q['on']}: no hole has its middle at {q['along']} {d}")
                p, g = max(here, key=lambda h: far * h[0][1 - axis])
                held[q["on"]][axis][d] = True
                said.hole(v, q["along"], [known(v, p_, g_) for p_, g_ in here if g_["view"] is v or not g_["closed"]], f"{q['on']}, {q['along']} {number(d)}")
                exact.append(all("frame" in g["rule"] for _, g in here))
                start = far * p[1 - axis] + (g["pieces"][0][2] if g["view"] is v else g["pieces"][-1][2]) / 2 + 1.2 / k
            else:
                leans = lambda f: f["kind"] == "wall" and .001 < abs(f["n"][axis]) < .999 and any(is_(b[axis], d) for b in f["box"])
                got = v.take(f"{q['along']} {d}", leans if d in q.get("corners", []) else v.at_line(axis, d)) if d else []
                if d:
                    said.size(v, q["along"], 0.0, d, f"{q['on']}, {q['along']} {number(d)}")
                start = max((max(far * f["box"][0][1 - axis], far * f["box"][1][1 - axis]) for f in got), default=max(far * v.low[1 - axis], far * v.high[1 - axis]) + 2.2) + .8 / k
                exact.append(False)
            ends.append(to((d, far * start) if axis == 0 else (far * start, d))), values.append(d)
        s.run(ends, values, q["numbers"], axis == 0, exact)

    for q in job.get("ring", []):                       # holes on a circle: its diameter, where the first stands and how far it is to the next
        s, to, k = places[q["on"]]
        its = [g for g in groups if g["view"].key == q["on"] and g["round"] and abs(g["round"] - q["d"]) < .02]
        if len(its) != 1:
            part.stop(f"{len(its)} kinds of holes on Ø{q['d']}, 1 meant in CAD/drawings.toml")
        g, c, exact = its[0], to((0, 0)), "frame" in its[0]["rule"]
        pair = q.get("pair")
        firsts = [p for p in g["spots"] if pair is None or is_((angle(p) - q["from"]) / q["step"], round((angle(p) - q["from"]) / q["step"]))]
        rest = [p for p in g["spots"] if not any(p is f for f in firsts)]
        if pair is not None and len(rest) != len(firsts):
            part.stop(f"the holes on Ø{q['d']} do not stand in pairs")
        for p, t in [(p, q["from"]) for p in firsts] + [(p, q["from"] + (pair or 0)) for p in rest]:
            n = round((angle(p) - t) / q["step"])
            if np.linalg.norm(out_at(t + n * q["step"], q["d"] / 2) - p) > .03:
                part.stop(f"the hole at {p.round(2)} is not where {t}° and steps of {q['step']}° on Ø{q['d']} put it")
        rings[q["on"]].append(g)
        s.line(*[to(out_at(t, q["d"] / 2)) for t in np.linspace(0, 360, 181)], colour=GREY, dash=(5, .8, .8, .8))
        ways = [90 * round(q["from"] / 90), q["from"], q["from"] + (pair or q["step"])]
        past = lambda r: r + math.copysign(2, r - q["d"] / 2)                 # its lines go on past the arc, inside the circle or out of it
        for t in ways[1:]:
            s.line(to(out_at(t, past(q["r"]))), to(out_at(t, q["d"] / 2)))
        round_ = round(360 / abs(q["step"]))
        steps = {round((angle(p) - q["from"]) / q["step"]) % round_ for p in firsts}
        times = sum((i + 1) % round_ in steps for i in steps)               # all round as many steps as holes, with a gap one less
        if times < len(steps) - 1:
            part.stop(f"the holes on Ø{q['d']} have more than one gap between them: one step of {q['step']}° does not say where they are")
        arcs = [(ways[0], ways[1], q["r"], ""), (ways[1], ways[2], q["r"], "" if pair else f"{times} ×")]
        if pair:                                        # and how far it is to the next pair, on an arc of its own
            arcs.append((q["from"], q["from"] + q["step"], q["r_step"], f"{times} ×"))
            s.line(to(out_at(q["from"] + q["step"], past(q["r_step"]))), to(out_at(q["from"] + q["step"], q["d"] / 2)))
            s.line(to(out_at(q["from"], past(q["r_step"]))), to(out_at(q["from"], past(q["r"]))))
        for (t0, t1, r, often), shift in zip(arcs, q.get("shift", [0, 0, 0])):
            s.angle(c, k * r, t0, t1, f"{number(abs(t1 - t0))}°", exact, shift, often)
        x, y = q["at"]
        tip, left = to(out_at(q["tip"], q["d"] / 2)), x < to(out_at(q["tip"], q["d"] / 2))[0]
        s.line(tip, (x + (2.5 if left else -2.5), y), (x, y)), s.arrow(tip, (x + (2.5 if left else -2.5), y))
        s.put(x + (-1.8 if left else 1.8), y, f"Ø{number(q['d'])}", across="right" if left else "left", exact=exact)

    for q in job.get("polar", []):                      # a slot that points at the middle: how far out its middle lies, and at what angle
        s, to, k = places[q["on"]]
        v = by[q["on"]]
        ends = np.array(list({tuple(f["at"].round(3)): f["at"] for f in v.take(f"Ø{q['rounds']}", lambda f: f["kind"] == "round" and is_(2 * f["r"], q["rounds"]))}.values()))
        m = ends.mean(0)
        if len(ends) != 2 or abs(np.cross([*(ends[1] - ends[0]), 0], [*m, 0])[2]) > .01 * np.linalg.norm(m):
            part.stop(f"the slot {q['rounds']} wide does not point at the middle")
        t, r, c = angle(m), np.linalg.norm(m), to((0, 0))
        s.line(c, to(m)), s.arrow(to(m), c), s.line(to(m), to(out_at(t, max(r + 5, q["r"] + 2))))
        turn = (90 - t + 89.99) % 180 - 89.99
        up = np.array([-math.sin(math.radians(turn)), -math.cos(math.radians(turn))])
        s.put(*(to(out_at(t, q["words_at"])) + 2.4 * up), f"R{number(r, 1)}", across="center", turn=turn, exact=True)
        s.angle(c, k * q["r"], 90 * round(t / 90 + q.get("lean", 0)), t, f"{number(abs(t - 90 * round(t / 90 + q.get('lean', 0))), 1)}°", True, q.get("shift", 0.0))
    for q in job.get("gap", []):                        # a width at a slant, between two points of a view
        s, to, k = places[q["on"]]
        found, (a, b) = measured(part, by[q["on"]], q["is"]), q["of"]
        for p in (a, b):
            stands(part, drawn[q["on"]], p, "a width", .02)
        if abs(np.linalg.norm(np.subtract(a, b)) - float(q["text"].format_map(found))) > .02:
            part.stop(f"from {a} to {b} it is not {q['text'].format_map(found)}")
        s.size(to(a), to(b), q["off"], q["text"].format_map(found) + (limits(tolerance(part, q)) if "ask" in q else "") + q.get("more", ""), out=q.get("out", 1))

    for g in groups:
        rule, v, calls = g["rule"], g["view"], g["rule"].get("call", [])
        which = f"the hole Ø{number(min(q[2] for q in g['pieces']))} at {g['spots'][0].round(2)} in view {v.key}"
        for ask in (rule, rule.get("fit", {})):
            if "ask" in ask:
                tolerance(part, ask)
        if sum(not c.get("apart", False) for c in calls) != 1:
            part.stop(f"{which}: one line says what they are together, and those to a hole that stands apart say so (`apart`)")
        for c in calls:
            w = by[c.get("on", v.key)]
            s, to, k = places[w.key]
            p = min(seen_from(g, w), key=lambda p: np.linalg.norm(p - np.array(c["hole"])))
            if np.linalg.norm(p - np.array(c["hole"])) > 1:
                part.stop(f"{which}: none of them is at {c['hole']}")
            n = 1 if c.get("apart") else len(g["spots"]) - sum(q.get("apart", False) for q in calls)
            rows = rows_of(g, n)
            behind = bool(w.away @ v.away < 0)
            its = rows["main"] + [r + " from behind 反面" * far for k_, far in (("before", behind), ("after", not behind)) for r in rows[k_]]
            s.leader(to(p), c["at"], its + ([c["more"]] if "more" in c else []), k * (g["pieces"][0][2] if w is v else g["pieces"][-1][2]) / 2, rule.get("frame", ()))
        if g not in rings[v.key]:
            for i in range(len(g["spots"])):
                if not any(all(any(is_(seen_from(g, w)[i][axis], d) for d in (0.0, *held[w.key][axis])) for axis in (0, 1)) for w in views if abs(abs(w.away @ v.away) - 1) < 1e-3):
                    part.stop(f"{which}: no size says where the one at {g['spots'][i].round(2)} is")

    for w in job.get("word", []):
        s, to, k = places[w["on"]]
        v = by[cuts[w["on"]]["view"]] if w["on"] in cuts else by[w["on"]]
        found = measured(part, v, w.get("of", {}))
        if "ask" in w:
            found["ask"] = limits(tolerance(part, w))
        text = w.get("text", "").format_map(found)
        if "tip" in w:
            if not w.get("free"):
                stands(part, drawn[w["on"]], w["tip"], f"the arrow of \"{text}\"")
            s.leader(to(w["tip"]), w["at"], text)
        elif text:
            for i, row in enumerate(text.split("\n")):
                s.put(w["at"][0], w["at"][1] + 4.5 * i, row)
    for f in job.get("frame", []):
        s, to, k = places[f["on"]]
        tolerance(part, f)
        at = np.array(f["at"], float)
        end = s.frame(*at, f["cells"])
        if "beside" in f:
            s.put(end + 1.2, at[1], f["beside"])
        if "to" in f:                                   # its arrow in line with a size: it speaks of the middle between that size's two ends
            s.line(f["to"], f.get("joint", (end, at[1]))), s.arrow(f["to"], f.get("joint", (end, at[1])))
        if "tip" in f:
            stands(part, drawn[f["on"]], f["tip"], f"the frame {' '.join(f['cells'])}")
            tip = to(f["tip"])
            near = np.array([np.clip(tip[0], at[0] + 1.5, end - 1.5), at[1] + math.copysign(2.8, tip[1] - at[1])]) if abs(tip[1] - at[1]) > 3 else np.array([at[0] if tip[0] < at[0] else end, at[1]])
            s.line(tip, near), s.arrow(tip, near)
    for d in job.get("datum", []):
        s, to, k = places[d["on"]]
        if "tip" in d:
            stands(part, drawn[d["on"]], d["tip"], f"the sign {d['letter']}")
        s.datum(to(d["tip"]) if "tip" in d else d["at"], d["way"], d["letter"])
    unnamed(part, by[views[0].key])
    if "whole" in job:
        whole(on(job["whole"]), by, job["whole"])
    for i, s in enumerate(pages):
        block(s, part, i + 1, len(pages))
        if runs := s.tangled():
            if not looking:
                part.stop(f"sheet {i + 1}: these run into each other: " + "; ".join(runs))
            print(f"sheet {i + 1}: " + "\n         ".join(runs))
    return groups, pages


def block(s, part, page, pages):
    """The title block: what holds for the whole part, in both languages."""
    job, (x, y, w, h) = part.job, (233.0, 242.0, 180.0, 48.0)
    s.axes.add_patch(plt.Rectangle((x, y), w, h, fc="white", ec=DARK, lw=THICK / 25.4 * 72, zorder=1))
    zh = chinese()
    general = job.get("general", "ISO 2768-m")
    finish = job.get("finish", "As machined: no coating, no blasting, no polishing\n保持机加工原色：不氧化、不喷砂、不抛光")
    rows = [(12, [(104, None, f"{called(part.name)}  {zh[called(part.name)]}"), (76, "Material 材料", job.get("metal", "EN AW-6061-T651"))]),
            (11, [(52, "General tolerance 未注公差", general), (52, "Surfaces 表面粗糙度", "~{Ra 3.2}  unless marked 未注处"), (40, "Threads 螺纹", "6H\ncutting tap 切削丝锥"), (36, "Unit 单位", "mm")]),
            (14, [(104, "Finish 表面处理", finish), (76, "Edges 锐边", "broken 倒钝 0.2–0.5\n3-face corners 三面尖角 R1, by hand 手工\ninside corners 未注内圆角 ≤ R0.5, in holes 孔底 ≤ R0.2")]),
            (11, [(104, "Sizes not shown 未注尺寸", f"as in the 3D file {part.file.name}, its threads at core size\n按 3D 文件，其中螺纹孔为底孔尺寸"), (20, "Scale 比例", scale(part.job["view"][0].get("scale", 1.0))), (17, "Sheet 张", f"{page} / {pages}"), (22, "Date 日期", f"{job['date']}"), (17, None, "")])]
    for high, cells in rows:
        at = x
        for wide, name, words in cells:
            s.axes.add_patch(plt.Rectangle((at, y), wide, high, fc="none", ec=DARK, lw=THIN / 25.4 * 72, zorder=1))
            if name:
                s.put(at + 1.5, y + 2.2, name, 5.8, colour=GREY, clear=False)
                for i, q in enumerate(words.split("\n")):
                    s.put(at + 1.5, y + (5.4 + 3.3 * i if "\n" in words else 7.2 if high < 12 else 7.8), q, 7 if "\n" in words else 9 if wide < 60 else 10, weight="bold" if "Material" in name else "normal", clear=False)
            elif words:
                s.put(at + 2, y + 5, words, 13, weight="bold", clear=False), s.put(at + 2, y + 9.8, sheet.line_of(part.name)["sku"], 7, colour=GREY, clear=False)
            at += wide
        y += high
    a, m = x + w - 14.2, y - 5.5                # first angle: a cone from the side, and to its right as seen from the left
    s.line((a, m - 1.6), (a + 5.6, m - 2.7), (a + 5.6, m + 2.7), (a, m + 1.6), (a, m - 1.6))
    for r in (1.6, 2.7):
        s.line(*[(a + 9.6 + r * math.cos(t), m + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 50)])
    s.line((a - 1, m), (a + 13, m), colour=GREY, dash=(3, .8, .8, .8))


# ------------------------------------------------------------------ in docs/drawings

def keep(part, pages):
    """The sheets as one PDF and as pictures into docs/drawings."""
    from PIL import Image
    DOCS.mkdir(parents=True, exist_ok=True)
    to, shots = DOCS / part.file.stem, []
    with PdfPages(to.with_suffix(".pdf"), metadata=dict(Title=f"{called(part.name)}, {sheet.line_of(part.name)['sku']}", Creator="CAD/drawing.py", CreationDate=None)) as pdf:
        for i, s in enumerate(pages):
            shot = io.BytesIO()
            pdf.savefig(s.figure)
            if i >= len(pages) / 2 and not s.lined:             # the Chinese ones: only in the PDF
                plt.close(s.figure)
                continue
            s.figure.savefig(shot, format="png", dpi=150)
            plt.close(s.figure)
            shots.append(f"{to.name}{f'-{i + 1}' if i else ''}.png")
            Image.open(shot).convert("RGB").quantize(96, dither=Image.Dither.NONE).save(DOCS / shots[-1], optimize=True)
    row = dict(name=part.name, file=to.name, pictures=shots, number=sheet.line_of(part.name)["sku"], cut=part.job["cut_from"], of=part.mark)
    MADE.write_text(json.dumps({k: v for k, v in sorted((made() | {cam.slug(part.name): row}).items()) if k in jobs()}, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(f"{part.name}: docs/drawings/{to.name}.pdf. Not answered yet: {', '.join(part.said) or 'nothing'}")


def made():
    return json.loads(MADE.read_text(encoding="utf-8")) if MADE.is_file() else {}


def wanted():
    """Every part that a shop makes for us: the milled, the turned, the sawn ones and the lock's pads."""
    return [p["name"] for kind in ("clampings", "turning") for p in tomllib.loads((solids.CAD / f"{kind}.toml").read_text(encoding="utf-8")).values()]


def settled(row):
    """Whose word a sheet has as it stands; empty if nobody's."""
    accepted = day(said_of(row["name"], row["of"], "accepted"))
    return day(was_read(row["name"], row["of"])) or (accepted and f"accepted by the master coordinator, {accepted}: a second reader's yes; what changed since, gone over by the coordinator")


def first_page():
    there, names = made(), wanted()
    rows = [there[cam.slug(n)] for n in names if cam.slug(n) in there]
    out = ["# Shop drawings", "An A3 sheet or more for each part that a shop makes for us, with the same name as the part's STEP file. The shape is the STEP file's; the sheet says what has to be hit. Each PDF is in English and Chinese. "
           "They are drawn anew one by one, every size on its own line and every hole with its data beside it, as [a shop wants them](../../.claude/skills/design-for-cnc/SKILL.md#the-2d-drawing): a sheet with a table of its holes is still of the old kind. "
           "A click on a picture opens the PDF. How each part is best held and cut is in [How each part is made](../making-sheets/README.md).",
           "They are written by [`CAD/drawing.py`](../../CAD/drawing.py): it measures every size on the drawn part, takes every tolerance from [the table of tolerances](../accuracy.md#what-the-shop-drawings-must-ask), "
           "and stops at a face of the part that no word names. So nothing is changed here by hand. `python CAD/drawing.py current` tells which drawing is older than its part.",
           "**No drawing goes to a shop before a second reader has gone over it.** Where little changed after the reader's yes, the master coordinator may go over just that and accept it. "
           "A sheet loses that word by itself when anything on it changes, and is open again."]
    look = lambda r: (f'<a href="{r["file"]}.pdf"><img src="{r["file"]}.png" alt="{called(r["name"])}" width="300"></a>', f"[{called(r['name'])}]({r['file']}.pdf)<br>{r['number']}", r["cut"])
    done, left = [r for r in rows if settled(r)], [r for r in rows if not settled(r)]
    if done:
        out += [f"## Settled: {len(done)}", sheet.beside(["", "Part", "Cut from", "Second reader"], *((*look(r), settled(r)) for r in done))]
    if left:
        out += [f"## Open: {len(left)}, not for a shop as they stand", "What is open on each stands beside it, with the way out of it. A row is a row of the table on the sheet.",
                sheet.beside(["", "Part", "Cut from", "What is open"], *((*look(r), jobs()[cam.slug(r["name"])].get("left", "no second reader has gone over it as it is now")) for r in left))]
    (DOCS / "README.md").write_text("\n\n".join(out) + "\n", encoding="utf-8", newline="\n")


def day(d):
    return f"{d.day} {d:%B %Y}" if d else ""


def behind():
    """Which drawings do not belong to the parts, words and tolerances as they are now; nothing if all do. Draws them all to see it."""
    there, now = made(), {k: v["name"] for k, v in jobs().items()}
    out = [f"{n}: a shop makes it, and it has no drawing in CAD/drawings.toml" for n in wanted() if cam.slug(n) not in now]
    for slug, n in now.items():
        try:
            part, _, pages = draw(n)
            [plt.close(s.figure) for s in pages]
            if slug not in there or there[slug]["of"] != part.mark:
                out.append(f"{n}: {'older than the part, its words or its tolerances' if slug in there else 'not drawn yet'}, python CAD/drawing.py")
        except SystemExit as e:
            out.append(str(e))
    out += [f"{r['name']}: a drawing that CAD/drawings.toml does not know any more" for slug, r in there.items() if slug not in now]
    files = {f for r in there.values() for f in (f"{r['file']}.pdf", *r["pictures"])} | {"README.md", MADE.name}
    lie = {f.name for f in DOCS.iterdir()} if DOCS.is_dir() else set()
    return out + [f"docs/drawings/{f}: missing" for f in sorted(files - lie)] + [f"docs/drawings/{f}: belongs to no drawing" for f in sorted(lie - files)]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    names = [v["name"] for v in jobs().values()]
    if sys.argv[1:] == ["current"]:
        left = behind()
        print("".join(f"FAIL  {q}\n" for q in left) + f"{len(made())} drawings in docs/drawings\nVerdict: {'FAIL' if left else 'pass'}")
        return 1 if left else 0
    if sys.argv[1:2] == ["look"]:
        globals()["looking"] = True
        for name in sys.argv[2:] or names:
            for i, s in enumerate(draw(name)[2]):
                s.figure.savefig(solids.REPO / "out" / "making" / f"look_{cam.slug(name)}{f'-{i + 1}' if i else ''}.png", dpi=125)
                plt.close(s.figure)
        return 0
    for name in sys.argv[1:] or names:
        part, _, pages = draw(name)
        keep(part, pages)
    first_page()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
