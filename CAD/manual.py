"""The assembly manual, made from the order of assembly (arm/order.toml): the model for its pictures, the pictures' views, and the page.

  python CAD/manual.py model      writes what Fusion needs: the arm as it is drawn now in one STEP file, each thing under its name, and the list of views (out/making/manual)
  (in Fusion)                     CAD/cam_fusion.py, run("pictures", "manual") until it says "finished", then run("close", "manual")
  python CAD/manual.py page       labels the pictures and writes docs/manual/README.md with them. The text: arm/order.toml, what to buy and print: BOM.csv, the cables: arm/cables.toml
  python CAD/manual.py draft      the same pages in out/making/draft, with pictures drawn by CAD/manual_draw.py in place of Fusion's
  python CAD/manual.py ways       can each part be brought to its place past what is already there? With numbers behind it, only these steps
  python CAD/manual.py check      can each part be brought to its place past what is already there, and are the pictures those of the arm as it is drawn now?

A picture shows what is there at a step, what the step adds in blue and drawn apart along the way it comes in (`way` in arm/order.toml), and its screws. The check moves
each part along that same way, from 300 mm off to its place, past everything that is there by then, wires that are laid already too. The arm stands in its zero pose. What it
does not see: hands and whether somebody can hold the part, how wires and ties come in, as they bend, and a joint's sockets, as a joint is a few plain cylinders here.

Drawn and labelled by the two scripts in tools/.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
import sys
import textwrap
import tomllib
from collections import Counter
from functools import lru_cache

import numpy as np
from OCP.BRep import BRep_Tool
from OCP.TopAbs import TopAbs_FACE, TopAbs_VERTEX
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS

import fasteners
import fit
import harness
import order
import solids
from dims import BENCH_TOP
from screws import HEAD_HIGH

sys.path[:0] = [str(solids.CAD / "bought"), str(solids.REPO / "arm"), str(solids.REPO / "tools")]
import placing
import write_steps

OUT = solids.REPO / "out" / "making" / "manual"
DOCS = solids.REPO / "docs" / "manual"
FITTED = harness.FITTED
OTHER = ("boards", "hotend", "wired camera")        # and with its other tool
SIZE = [1920, 1440]                     # as in the OpenTrickler manual
KEYS = {2.5: 2.0, 3.0: 2.5, 8.0: 6.0}   # mm, the hex key by the screw's thread
AWAY = 300.0                            # mm: from so far off a part is brought in
CLOSE = 2.6                             # a picture is at most so many times as wide as what the step adds ...
LEAST = 150.0                           # ... but shows this much, mm
NOT_BY_NAME = {"holder of the touch probe, post": "MET-PROBE-POST", "holder of .*, post": "MET-HOLDER-POST", "holder of .*, plate": "MET-HOLDER-PLATE", "holder of .*, foot": "MET-HOLDER-FOOT",
               "bench strip": "MET-BENCH-STRIP", "tool plate": "MET-TOOL-PLATE"}      # drawn here under names BOM.csv does not know


# ---------------------------------------------------------------- what is there

def screw(thread, head):
    """A socket head cap screw from fasteners.rods()'s two cylinders, with its hexagon."""
    from OCP.BRepAlgoAPI import BRepAlgoAPI_Fuse
    from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace, BRepBuilderAPI_MakePolygon
    from OCP.BRepPrimAPI import BRepPrimAPI_MakePrism
    from OCP.gp import gp_Vec
    (a, b, d), (at, top, wide) = thread, head
    high = np.linalg.norm(top - at)
    out = (top - at) / high
    u = np.cross(out, [1, 0, 0] if abs(out[0]) < .9 else [0, 1, 0])
    u, r, corners = u / np.linalg.norm(u), KEYS[d] / math.sqrt(3), BRepBuilderAPI_MakePolygon()
    for t in np.radians(range(0, 360, 60)):
        corners.Add(solids.pnt(top - out * high * .5 + r * (math.cos(t) * u + math.sin(t) * np.cross(out, u))))
    corners.Close()
    hexagon = BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(corners.Wire()).Face(), gp_Vec(*(out * high))).Shape()
    return solids.pieces(solids.cut(BRepAlgoAPI_Fuse(solids.cylinder(a, b, d), solids.cylinder(at, top, wide)).Shape(), hexagon))[0]


@lru_cache
def screws():
    """Every group of screws: name -> dict(what it holds or sits on, size, length, the way it goes in, its rods)."""
    lengths = {key: (size, long) for size, long, _, _, _, _, key in fasteners.listed()}
    out = {}
    for g in fasteners.rods():
        a, b, d = g["rods"][0]
        size, long = lengths.get(g["name"], (f"M{d:g}", round(float(np.linalg.norm(b - a)))))
        out[g["name"]] = dict(g, size=size, long=long, into=(b - a) / np.linalg.norm(b - a))
    return out


def joint_model(j):
    """The maker's own model of a joint where it stands on the arm; the plain cylinders if his file is not here."""
    s, file = j["spec"], solids.REPO / "Hardware" / "vendor" / "models" / j["spec"].get("vendor_file", "none")
    if not file.is_file():
        return [p for group in solids.joint_shapes(j).values() for p in group]
    own, arm = np.column_stack(placing.frame(s["model_axis"])), np.column_stack(placing.stand(j))
    turn = arm @ own.T
    return solids.pieces(solids.placed(solids.step(file), np.column_stack([turn, j["face"] - turn @ np.array(s["model_output_face"])])))


@lru_cache
def things():
    """All that can be drawn: name -> its solids, or for one of our own boards and printed parts (which, where, how it lies). A printed part that arm/bought.toml knows as
    several boxes has the name of the one that shows it. Rooms that are only kept free are not there."""
    import room
    out = {n: [s] for n, s in solids.parts().items()} | {n: joint_model(j) for n, j in solids.joints().items()}
    for s, pieces in [*solids.bought(OTHER), *solids.bought(FITTED)]:
        if ", room for" in s["name"] or "board" in s and not s.get("shown"):
            continue
        out[s["name"]] = tuple(s["board"]) if "board" in s else pieces
    out |= {f"screws, {n}": [screw(g["rods"][i], g["rods"][i + 1]) for i in range(0, len(g["rods"]), 2)] for n, g in screws().items()}
    out = {n: s for n, s in out.items() if not n.startswith("tool plate, lobe")} | {"tool plate": [solids.tool_parts()["tool plate"]]}
    out |= {n: [s] for n, s in room.holders() if "screw" not in n} | {n: [s] for n, s in room.strips()}
    return out | {"bench top": [solids.box([-165, -165, -BENCH_TOP], [165, 165, 0])]}      # a piece of it


@lru_cache
def records():
    """Every step: what is there before it (`old`), what it adds (`new`: name -> how far apart it is drawn), its screws, the cables it lays or plugs in, and its page and section."""
    known, units, out, section, page_ = tuple(fit.everything()[0]), {}, [], None, None
    draw, seen = things(), False
    for number, step in enumerate(order.steps(), 1):
        name = step.get("apart", "arm")
        unit, way = units.setdefault(name, []), {k: sum(legs(v)) for k, v in step.get("way", {}).items()}
        new = {}
        for t in step.get("takes", []):
            new |= dict.fromkeys(units.pop(t), way.get(t, np.zeros(3)))
        now = order._names(step, known)
        new |= {n: way.get(order.like(n, way), np.zeros(3)) for n in now if n in draw}
        held = [n for n, g in screws().items() if n in step.get("screws", []) or g["holds"] in now and g["holds"] is not None]
        for n in held:                                                      # outside whatever comes from the same side
            g, back = screws()[n], -screws()[n]["into"]
            new[f"screws, {n}"] = back * (max([0.0, *(float(w @ back) for m, w in new.items() if not m.startswith("screws"))]) + g["long"] + HEAD_HIGH.get(g["rods"][1][2], 3.0) + 12.0)
        shows = {n: sum(legs(step["shows"][k])) for n in draw if (k := order.like(n, step.get("shows", {})))}
        page_, section = step.get("page", page_), step.get("section", None if "page" in step else section)
        drawn, bare = harness.lines(number), [n for n in dict.fromkeys(unit) if "only" in step and not order.like(n, step["only"]) or order.like(n, step.get("without", []))]
        put = dict(new)
        if drawn and "see" in step:                                         # its wires are drawn over the picture, in their colours; what a cable ends at stands in its place
            holds = tuple(harness.owner(e["thing"]) for x in drawn for e in x["ends"] if e["now"])
            put = {n: np.zeros(3) if n.startswith(holds) or re.fullmatch(r"J\d plug, (?!cap|empty).*", n) else w for n, w in new.items() if not solids.bought_items.is_wire(n)}
        blue = [n for n in (put | shows) if n != "bench top" and (unit or order.like(n, way) or n.startswith("screws"))]           # what a unit begins with comes to nothing
        out.append(dict(number=number, step=step, page=page_, section=section, lines=drawn, links=harness.linked()[number - 1], old=[n for n in dict.fromkeys(unit) if n not in bare], new=put | shows, blue=blue,
                        screws=held, adds=now, name=f"{number:02d}-" + "-".join("".join(c if c.isalnum() else " " for c in step["do"].lower()).split()[:5])))
        seen = seen or "see" in step
        if seen:                                                            # what hangs under the bench before the first picture is not drawn
            unit += [n for n in new if n not in unit and n in draw] + [n for n in shows if n not in unit and n.startswith(("holder", "bench"))]
    return out


def pictures():
    """The steps that have a picture."""
    return [p for p in records() if "see" in p["step"]]


# ---------------------------------------------------------------- the cables of a step: how they are drawn over its picture

WIRE, LANE = 9, 24                      # px: a cable's line, and from one to the next where they lie side by side
CLEAR = 16                              # px of clear paper round a cable's label
ROOM = 0, 110, 220, 330                 # px: so near an end that has no label yet another end's label costs; tried one after the other
HIDES = 500                             # what a label costs that lies wholly on the grey of the arm, in px of pointer
AROUND = 60                             # px round an end that no label covers: one has to see where it is
RIM = 30                                # px: a cable that leaves the picture ends so far from its edge
ALONG = 8                               # what a mm of pointer over a cable costs, against one over anything else


# ---------------------------------------------------------------- for Fusion

def shapes_of(name):
    """A thing's solids where it is on the arm."""
    shape = things()[name]
    return [solids.own_board(dict(board=shape))] if isinstance(shape, tuple) else shape


@lru_cache
def corners(name):
    """The corners of a thing's box where it is on the arm, mm."""
    box = fit._box(write_steps.compound(shapes_of(name)))
    a, b = box.CornerMin(), box.CornerMax()
    return np.array([[x, y, z] for x in (a.X(), b.X()) for y in (a.Y(), b.Y()) for z in (a.Z(), b.Z())])


def camera(p):
    """The view's camera: from the step's side, near enough to see what it adds."""
    d = np.array(p["step"]["see"], float)
    d, z = d / np.linalg.norm(d), np.array([0, 0, 1.0 if d[2] >= 0 else -1.0])
    right = np.cross(z, d) / np.linalg.norm(np.cross(z, d))
    up = np.cross(d, right)
    flat = lambda q: np.column_stack([q @ right, q @ up])
    new = np.concatenate([*[flat(c) for n, w in p["new"].items() for c in (corners(n), corners(n) + w)], *[flat(q) for x in p["lines"] for q, _ in x["strands"]]])
    every = np.concatenate([new, *[flat(corners(n)) for n in p["old"]]])
    tall = lambda q: max(np.ptp(q[:, 1]), np.ptp(q[:, 0]) * SIZE[1] / SIZE[0])
    drawn = lambda o: [q for x in o["lines"] for q, _ in x["strands"]] if "near" not in o["step"] else []
    if drawn(p):                                                            # one frame for all of a section's cables seen from here
        new = np.concatenate([flat(q) for o in pictures() if (o["page"], o["step"]["see"], o["links"]) == (p["page"], p["step"]["see"], p["links"]) for q in drawn(o)])
        at = (new.min(0) + new.max(0)) / 2
        return dict(direction=d.tolist(), up=z.tolist(), target_mm=(at[0] * right + at[1] * up).tolist(), extents=float(tall(new) / .7) / 10)
    if "near" in p["step"]:
        new = np.concatenate([flat(corners(n)) for n in (*p["old"], *p["new"]) if order.like(n, p["step"]["near"])])
    whole, near = tall(every) / .7, max((1.5 if "near" in p["step"] else CLOSE) * tall(new), LEAST * (.7 if "near" in p["step"] else 1))
    middle = (every if whole <= near else new)
    at = (middle.min(0) + middle.max(0)) / 2
    return dict(direction=d.tolist(), up=z.tolist(), target_mm=(at[0] * right + at[1] * up).tolist(), extents=float(min(whole, near)) / 10)


def views():
    """What Fusion draws: for each picture what is shown, what is drawn apart and how far, what is blue, and the camera."""
    named, out = lambda n: f"^arm:1+{as_named(n)}:1+", []
    for p in pictures():
        out.append(dict(name=p["name"], show=[named(n) for n in dict.fromkeys([*p["old"], *p["new"]])], explode=[dict(match=named(n), offset_mm=w.tolist()) for n, w in p["new"].items() if w.any()],
                        highlight=[named(n) for n in p["blue"]], camera=camera(p)))
    return out


@lru_cache(maxsize=None)
def outlines(name):
    return [outline(s) for s in shapes_of(name)]


def outline(shape):
    """A drawn shape in numbers that do not depend on who wrote its file or when: how many faces it has, and its corner points to 0.01 mm."""
    faces, points, e = 0, [], TopExp_Explorer(shape, TopAbs_FACE)
    while e.More():
        faces += 1
        e.Next()
    e.Init(shape, TopAbs_VERTEX)
    while e.More():
        p = BRep_Tool.Pnt_s(TopoDS.Vertex(e.Current()))
        points.append((p.X(), p.Y(), p.Z()))
        e.Next()
    return faces, sorted({tuple(p) for p in steady(points)})


def steady(x, step=.01):
    """Numbers in whole steps, so that a last digit that comes out differently does not count. The odd bit keeps round sizes off the edge between two steps."""
    return np.floor(np.asarray(x, float) / step + .3217).astype(int).tolist()


@lru_cache
def mark():
    """Changes with every drawn shape that is in a picture and with every view, and with nothing else: not with the program that wrote the STEP file, the folder or the day."""
    said = hashlib.md5()
    for n in sorted({n for p in pictures() for n in [*p["old"], *p["new"]]}):
        said.update(repr((n, outlines(n))).encode())
    for v in views():
        cam = v["camera"]
        said.update(repr((v["name"], v["show"], v["highlight"], [(e["match"], steady(e["offset_mm"])) for e in v["explode"]],
                          steady(cam["direction"], .001), steady(cam["up"], .001), steady(cam["target_mm"], .1), steady(cam["extents"], .1))).encode())
    return said.hexdigest()


def as_named(n):
    """A thing's name in Fusion, which renames a printed part or board that is called as its own file is."""
    return f"{n}, on the arm" if isinstance(things()[n], tuple) and things()[n][0] == n else n


def model():
    wanted, draw = {n for p in pictures() for n in [*p["old"], *p["new"]]}, things()
    OUT.mkdir(parents=True, exist_ok=True)
    write_steps.write(OUT / "arm.step", "arm", [(n, draw[n]) for n in sorted(wanted) if not isinstance(draw[n], tuple)], [(as_named(n), *draw[n]) for n in sorted(wanted) if isinstance(draw[n], tuple)])
    (OUT / "views.json").write_text(json.dumps(dict(mark=mark(), size=SIZE, views=views()), indent=1), encoding="utf-8")
    print(f"{len(wanted)} things, {len(views())} pictures: {(OUT / 'arm.step').stat().st_size / 1e6:.0f} MB")


# ---------------------------------------------------------------- the page

def free_place(ink, wide, high, near):
    """The middle of the clear place for a label that lies nearest to a point of the picture; None if there is none."""
    import manual_annotate
    m = manual_annotate.MARGIN + 2
    full = np.pad(np.asarray(ink, bool), m, constant_values=False).astype(np.int32).cumsum(0).cumsum(1)
    full = np.pad(full, ((1, 0), (1, 0)))
    h, w = high + 2 * m, wide + 2 * m
    dark = full[h:, w:] - full[:-h, w:] - full[h:, :-w] + full[:-h, :-w]
    y, x = np.nonzero(dark == 0)
    if not len(x):
        return None
    k = np.argmin((x + wide / 2 - near[0]) ** 2 + (y + high / 2 - near[1]) ** 2)
    return int(x[k] + wide // 2), int(y[k] + high // 2)


def labels(p, raw):
    """What stands in a picture: at its screws how many of which, and once how they are tightened. Each label in the clear place nearest to the screws."""
    import manual_annotate as ma
    from PIL import Image, ImageDraw
    if not p["screws"] and "turned" not in p["step"]:
        return []
    img = Image.open(raw).convert("RGB")
    ink, draw, cam, out = ma.recolour(img), ImageDraw.Draw(img), json.loads((raw.parent / (raw.name + ".json")).read_text(encoding="utf-8")), []
    groups = {}
    for n in p["screws"]:
        g = screws()[n]
        groups.setdefault((g["size"], g["long"], order.tight(n)), []).append(n)

    def put(label, near):
        x0, y0, x1, y1 = (ma.pill_box if label["type"] == "pill" else ma.note_box)(draw, label)[0]
        at = free_place(ink, x1 - x0, y1 - y0, near)
        if at is None:
            raise SystemExit(f"{p['name']}: no clear place for \"{label.get('text') or label['title']}\"")
        label["at"] = list(at) if label["type"] == "pill" else [at[0] - (x1 - x0) // 2, at[1] - (y1 - y0) // 2]
        x0, y0, x1, y1 = (ma.pill_box if label["type"] == "pill" else ma.note_box)(draw, label)[0]
        ImageDraw.Draw(ink).rectangle((x0, y0, x1, y1), fill=1)
        out.append(label)
        return at

    for (size, long, how), names in groups.items():
        middle = np.mean([corners(f"screws, {n}").mean(0) + p["new"][f"screws, {n}"] for n in names], axis=0)
        count = sum(len(screws()[n]["rods"]) // 2 for n in names)
        at = put(dict(type="pill", text=f"{count}x {size}x{long} SHCS", at=[0, 0]), ma.to_px(cam, middle))
        title = (how.split(",")[0] if "N·m" in how else "BY HAND") + (", NO THREAD GLUE" if "no thread glue" in how else ", THREAD GLUE")
        at = put(dict(type="note", title=title, lines=[f"{KEYS[screws()[names[0]]['rods'][0][2]]:g} mm hex key"], at=[0, 0]), at)
    if "turned" in p["step"]:
        put(dict(type="note", title="TURNED OVER", lines=[p["step"]["turned"]], at=[0, 0]), (260, 120))
    return out


def over(picture, p, cam):
    """The cables of a step drawn over its picture: each a line in the colour of its signal, from a dot to a ring; a ring with a dot goes on upwards. At both ends its name and where that is."""
    import manual_annotate as ma
    from itertools import permutations
    from PIL import Image, ImageDraw
    from scipy import ndimage
    img = Image.open(picture).convert("RGB")
    seen = np.asarray(img).astype(int)
    dark, blue = np.abs(seen - ma.BG).max(axis=2) > 40, seen[..., 2] - seen[..., 0] > 45
    spots, _ = ndimage.label(dark, np.ones((3, 3)))
    for k, box in enumerate(ndimage.find_objects(spots), 1):                # a label may lie on a spare hole of the plate, on nothing else
        if max(e.stop - e.start for e in box) < 30:
            dark[box] &= spots[box] != k
    plain = dark & ~blue                                                    # grey, what was there before: a label lies on it only where the paper has no room
    ink, edge, grey, text = Image.fromarray(blue).convert("1"), (45, 48, 52), (110, 112, 118), ma.font(26)
    on, px = ImageDraw.Draw(ink), lambda q: np.array(ma.to_px(cam, q), float)
    for label in p.get("labels", []):
        on.rectangle((ma.pill_box if label["type"] == "pill" else ma.note_box)(ImageDraw.Draw(img), label)[0], fill=1)

    def laid(x, lane):
        """A cable's strands in the picture, in its lane beside the others wherever they share the bundle."""
        out = []
        for points, shared in x["strands"]:
            q, same = [px(points[0])], [shared[0]]
            for a, b in zip(points[1:], shared[1:]):                       # points that fall together from this side are one
                if np.linalg.norm(px(a) - q[-1]) > 12:
                    q.append(px(a))
                    same.append(b)
            if np.linalg.norm(px(points[-1]) - q[-1]) > .5:
                q[-1], same[-1] = px(points[-1]), shared[-1]
            way = np.diff(q, axis=0) / np.linalg.norm(np.diff(q, axis=0), axis=1)[:, None]
            for k in np.flatnonzero(same):
                a, b = way[max(k - 1, 0)], way[min(k, len(way) - 1)]
                n = np.array([-a[1] - b[1], a[0] + b[0]])
                q[k] = q[k] + n / max(n @ n / 2, .5) * lane
            out.append(np.array(q))
        return out

    def crossings(all_):
        """How often one cable's line crosses another's."""
        turn = lambda a, b, c: (b[..., 0] - a[..., 0]) * (c[..., 1] - a[..., 1]) - (b[..., 1] - a[..., 1]) * (c[..., 0] - a[..., 0])
        count = 0
        for i, one in enumerate(all_):
            for two in all_[:i]:
                for q in one:
                    for r in two:
                        a, b, c, d = q[:-1, None], q[1:, None], r[None, :-1], r[None, 1:]
                        count += int(((turn(a, b, c) * turn(a, b, d) < 0) & (turn(c, d, a) * turn(c, d, b) < 0)).sum())
        return count

    many = len(p["lines"])
    orders = [[laid(x, (lane - (many - 1) / 2) * LANE) for x, lane in zip(p["lines"], lanes)] for lanes in permutations(range(many))]
    best = [[ma.smooth([tuple(v) for v in q], 10) for q in strands] for strands in min(orders, key=crossings)]
    fine, twice = Image.new("RGBA", (img.width * 2, img.height * 2)), lambda *v: tuple(2 * e for e in v)
    d = ImageDraw.Draw(fine)

    def stroke(points, colour, wide):
        q = np.array(points, float)
        far = np.concatenate([[0], np.linalg.norm(np.diff(q, axis=0), axis=1).cumsum()])
        for t in np.arange(0, far[-1], .7):
            x, y = np.interp(t, far, q[:, 0]), np.interp(t, far, q[:, 1])
            d.ellipse(twice(x - wide / 2, y - wide / 2, x + wide / 2, y + wide / 2), fill=colour)

    def within(q):
        """A line's pieces inside the picture, and whether its beginning and its end are."""
        q = np.array(q, float)
        far = np.concatenate([[0], np.linalg.norm(np.diff(q, axis=0), axis=1).cumsum()])
        q = np.column_stack([np.interp(np.arange(0, far[-1], 4), far, q[:, i]) for i in (0, 1)] if far[-1] > 8 else [q[:, 0], q[:, 1]])
        there = ((q > RIM) & (q < np.array(img.size) - RIM)).all(axis=1)
        steps_ = np.flatnonzero(np.diff(np.concatenate([[0], there, [0]])))
        return [q[a:b] for a, b in zip(steps_[::2], steps_[1::2]) if b - a > 1], (there[0], there[-1])

    cuts = [[within(q) for q in strands] for strands in best]
    best = [[piece for pieces, _ in strands for piece in pieces] for strands in cuts]
    marks, off = [], set()                                                  # off: the ends that lie outside the picture, where a line has its label where it leaves it
    for x, strands in zip(p["lines"], best):
        for wide, colour in ((WIRE + 5, edge), (WIRE, x["colour"])):
            for q in strands:
                stroke(q, colour, wide)
        for q in strands:
            on.line([tuple(v) for v in q], fill=1, width=WIRE + 24)
    for x, strands in zip(p["lines"], cuts):
        for side in (0, 1):
            tips = {tuple(pieces[-1 if side else 0][-1 if side else 0]): ends[side] for pieces, ends in strands if pieces}
            if not all(tips.values()):
                off.add((x["title"], side))
            if tips:
                marks.append((x, side, list(tips)))
    under = Image.new("1", img.size)
    for strands in best:
        for q in strands:
            ImageDraw.Draw(under).line([tuple(v) for v in q], fill=1, width=WIRE + 9)
    taken = Image.new("1", img.size)                                        # what a pointer keeps clear of
    block = ImageDraw.Draw(taken)
    disc = lambda to, c, r, **how: to.ellipse(twice(c[0] - r, c[1] - r, c[0] + r, c[1] + r), **how)
    for x, side, tips in marks:
        for t in [] if (x["title"], side) in off else tips:
            disc(d, t, 13, fill=edge)
            disc(d, t, 11, fill=ma.BG if side else x["colour"])
            if side:
                disc(d, t, 11, outline=x["colour"], width=10)
            if x["ends"][side]["state"].startswith("through"):
                disc(d, t, 4, fill=edge)
            on.ellipse((t[0] - AROUND, t[1] - AROUND, t[0] + AROUND, t[1] + AROUND), fill=1)
            block.ellipse((t[0] - 17, t[1] - 17, t[0] + 17, t[1] + 17), fill=1)
    def wrap(t, n):
        for whole in ("comes later", "connected later", "5 V", "the joint", "base joint", "shoulder joint", "elbow joint"):         # not parted at the end of a row
            t = t.replace(whole, whole.replace(" ", "\u00a0"))
        return [r.replace("\u00a0", " ") for r in textwrap.wrap(t, n)]

    signs, groups = [], {}
    for x, side, tips in marks:                                             # ends that leave the picture as one bundle, or sit in one lug, have one label
        end = x["ends"][side]
        if x["laid"] or end["now"] and (x["title"], side) not in off:       # of a cable that was there before, only the end that is plugged now
            through = end["state"].startswith("through")
            if (x["title"], side) in off:
                groups[x["title"], side] = [(x, side, tips)]
            else:
                groups.setdefault((end["state"], side) if through else (end["said"], *(round(v / 8) for v in tips[0])), []).append((x, side, tips))
    for key, group in groups.items():
        rows, single, through = [], len(group) == 1, str(key[0]).startswith("through")
        if not single:
            rows.append(((heading(key) if through else key[0]) + ":", True, None, True))
        for x, side, _ in group:
            end, name = x["ends"][side], wrap(x["title"], 26 if single else 38)
            way = ("to " if side else "from ") + end["said"]
            at = "" if end["thing"] == "power box" else end["at"]           # it stands outside the picture: its terminals are in the text
            if not x["laid"]:
                other = x["ends"][1 - side]
                more = [*wrap(at, 30), *wrap(("from " if side else "to ") + other["said"], 30)] if single else []
            elif single:
                more = [*wrap(way + (", " + heading((end["state"], side)) if through else dict(later=", comes later", waits=", connected later").get(end["state"], "")), 26), *wrap(at, 30)]
            else:
                more = wrap(way + (f", {at}" if at else ""), 38) if through else []
            rows += [(r, k < len(name), x["colour"], k == 0) for k, r in enumerate([*name, *more])]
        tips = sorted(m[2][0] for m in group)
        signs.append(dict(rows=rows) | (dict(tips=group[0][2]) if single or not through else dict(outer=(tips[0], tips[-1]))))
    for g in signs:
        g["size"] = int(max(d.textlength(r, font=text) for r, *_ in g["rows"])) + 44, 34 * len(g["rows"]) + 20
        if "outer" in g:                                                    # its pointer starts at the outer ring that has the shorter way
            g["tips"] = [min(g["outer"], key=lambda t: clear_place(ink, plain, np.asarray(taken), np.asarray(under), *g["size"], [t], [], 0)[0])]
    found = []
    for room in ROOM:
        for turn_ in ((0, -1), (0, 1), (1, 0), (-1, 0)):                    # from the bottom, the top, the left, the right
            now, busy, lines_, places = ink.copy(), taken.copy(), under.copy(), []       # a pointer crosses a cable or another pointer, but does not run along it
            on, block, along = ImageDraw.Draw(now), ImageDraw.Draw(busy), ImageDraw.Draw(lines_)
            queue, whole = sorted(signs, key=lambda g: float(np.mean(g["tips"], axis=0) @ turn_)), 0.0
            for i, g in enumerate(queue):
                cost, place = clear_place(now, plain, np.asarray(busy), np.asarray(lines_), *g["size"], g["tips"], [t for o in queue[i + 1:] for t in o["tips"]], room)
                if place is None:
                    break
                (wide, high), (x0, y0) = g["size"], place
                feet = [np.clip(t, (x0 + 12, y0 + 12), (x0 + wide - 12, y0 + high - 12)) for t in g["tips"]]
                places.append((g, place, feet))
                whole += cost
                for to in (on, along):
                    for t, f in zip(g["tips"], feet):
                        to.line((*t, *f), fill=1, width=9)
                for to in (on, block):
                    to.rectangle((x0, y0, x0 + wide, y0 + high), fill=1)
            else:
                found.append((whole, places))
    if not found:
        raise SystemExit(f"{p['name']}: no clear places for the labels of its {many} cables")
    for g, place, feet in min(found, key=lambda q: q[0])[1]:
        g["at"], g["feet"] = place, feet
    for g in signs:
        for t, f in zip(g["tips"], g["feet"]):
            d.line(twice(*(np.array(t) + (f - t) / np.linalg.norm(f - t) * 13), *f), fill=grey, width=5)
    for g in signs:
        (wide, high), (x0, y0) = g["size"], g["at"]
        d.rounded_rectangle(twice(x0, y0, x0 + wide, y0 + high), 20, fill=(255, 255, 255), outline=edge, width=4)
        for k, (r, first, colour, begins) in enumerate(g["rows"]):
            if colour:                                                      # one bar beside all the rows of a cable
                ends = k + 1 == len(g["rows"]) or g["rows"][k + 1][3]
                d.rectangle(twice(x0 + 9, y0 + 10 + 34 * k + 4 * begins, x0 + 19, y0 + 10 + 34 * (k + 1) - 4 * ends), fill=colour)
            d.text(twice(x0 + 30, y0 + 27 + 34 * k), r, font=ma.font(52), fill=edge if first else grey, anchor="lm")
    fine = fine.resize(img.size, Image.LANCZOS)
    img.paste(fine, (0, 0), fine)
    img.save(picture)


def heading(key):
    """Where a cable leaves the picture, in words: (its state, 1 for its far end and 0 for its near one)."""
    return ("on through " if key[1] else "out of ") + harness.JOINTS[key[0].split()[1]]


def clear_place(ink, plain, taken, under, wide, high, tips, others, room):
    """What it costs, px, and the upper left corner of the clear place for a label from which every pointer reaches its tip past the other ends, pointers and labels, by a short way, and that leaves the ends still without a label (`others`) room for theirs."""
    m = CLEAR
    h, w = high + 2 * m, wide + 2 * m

    def covered(what):
        full = np.pad(np.pad(np.asarray(what, bool), m).astype(np.int32).cumsum(0).cumsum(1), ((1, 0), (1, 0)))
        return (full[h:, w:] - full[:-h, w:] - full[h:, :-w] + full[:-h, :-w])[::6, ::6]

    y, x = np.nonzero(covered(ink) == 0)
    if not len(x):
        return np.inf, None
    corner = np.column_stack([x, y]) * 6.0                                  # upper left, for each clear place
    feet = [np.clip(t, corner + 12, corner + (wide - 12, high - 12)) for t in tips]
    long = sum(np.linalg.norm(f - t, axis=1) for f, t in zip(feet, tips)) + HIDES * covered(plain)[y, x] / (h * w)
    for o in others:
        long = long + 4 * np.maximum(0, room - np.linalg.norm(np.clip(o, corner, corner + (wide, high)) - o, axis=1))
    best = np.inf, None
    for k in np.argsort(long):
        if long[k] >= best[0]:
            break
        cost = long[k]
        for f, t in zip(feet, tips):
            far = np.linalg.norm(f[k] - t)
            on = (np.array(t) + (f[k] - t) * np.linspace(min(19 / max(far, 19), 1), 1, max(int(far / 3), 2))[:, None]).astype(int)
            cost += np.inf if taken[on[:, 1], on[:, 0]].any() else ALONG * 3 * under[on[:, 1], on[:, 0]].sum()
        if cost < best[0]:
            best = cost, (int(corner[k, 0]), int(corner[k, 1]))
    return best


def colour_key(to):
    """What the colours of the lines mean: one picture, the same wherever cables are drawn."""
    import manual_annotate as ma
    from PIL import Image, ImageDraw
    import wiring
    sorts = [(n, s) for n, s in wiring.load()["signal"].items()]
    img = Image.new("RGB", (1920, 90 * math.ceil(len(sorts) / 3) + 60), ma.BG)
    d, big, small, edge = ImageDraw.Draw(img), ma.font(32), ma.font(26), (45, 48, 52)
    for i, (n, s) in enumerate(sorts):
        x, y = 50 + 625 * (i % 3), 75 + 90 * (i // 3)
        d.line((x, y, x + 90, y), fill=edge, width=WIRE + 5)
        d.line((x + 2, y, x + 88, y), fill=harness.SHADE[s["drawn"]], width=WIRE)
        d.text((x + 115, y - 16), n, font=big, fill=edge, anchor="lm")
        d.text((x + 115, y + 20), "wires: " + ", ".join(s["colours"]) if s.get("colours") else "all else", font=small, fill=(110, 112, 118), anchor="lm")
    img.save(to)


def told(p):
    """The cables of a step in words, a line for each: what it lays, from where to where; then what goes into the sockets it is about."""
    out, there = [], lambda e: e["said"] + (f" ({e['at']})" if e["at"] else "")
    for x in p["lines"]:
        if x["laid"]:
            c = harness.harness()[x["names"][0]]
            through = next((heading((e["state"], 1)) for e in x["ends"][1:] if e["state"].startswith("through")), "")
            out.append(f"- **{x['title']}**, {c['signal']}, drawn {c['drawn']}: from {there(x['ends'][0])} to {there(x['ends'][1])}{', ' + through if through else ''}.")
    into = [(e, x, x["ends"][1 - i]) for x in p["lines"] if not x["laid"] for i, e in enumerate(x["ends"]) if e["now"]]
    if into:
        out += ["", "Plugged in now, laid before:", ""]
        out += [f"- **{x['title']}** into {there(e)}; its other end is at {o['said']}." for e, x, o in into]
    return out


def cable(c):
    """What a cable is made of: its ends, its pins with the colour of each wire, its lengths."""
    import wiring
    text, pins = wiring.load(), {}
    turns = {w["name"]: w.get("turns") for w in text["line"]}

    def one(name):
        k = harness.harness()[name]
        rows = [(what, colour, a, b) for (a, b), colour, what in zip(k["wires"], k["colours"], carried(name))]
        return dict(ends=k["ends"], rows=rows, mm=k["mm"], turns=turns[k["line"]], kind=next(w["kind"] for w in text["line"] if w["name"] == k["line"]))

    own = one(c["name"])
    beside = one(c["with"]) if "with" in c else None
    pins = {f"pin {i}": r[1] for i, r in enumerate(own["rows"], 1)} | ({"beside": beside["rows"][0][1], "with": beside["mm"]} if beside else {})
    return own, beside, dict(cut=own["mm"], more=math.ceil(own["mm"] * 1.05 / 10) * 10, **pins)


def carried(name):
    """What each wire of a cable carries, in words."""
    import cables
    text, c = cables.load(), harness.harness()[name]
    there = cables.places(text, cables.sorts(text, lambda *_: None))
    return ["CAN reference" if c["signal"] == "CAN reference" else cables.pin(there, c["ends"][0], a)[2] for a, _ in c["wires"]]


def cable_picture(c, to):
    """Which pin goes to which: drawn as a plan, with the wires' colours. Below, each plug as the builder holds it: wires towards the eye, latch up."""
    import manual_annotate as ma
    from PIL import Image, ImageDraw
    own, beside, _ = cable(c)
    img = Image.new("RGB", (1920, 960), ma.BG)
    d, big, small, ink = ImageDraw.Draw(img), ma.font(38), ma.font(30), (45, 48, 52)
    shade = harness.SHADE
    rows = own["rows"] + (beside["rows"] if beside else [])
    at = lambda pin: 210 + 110 * (int(pin.rsplit(".", 1)[1]) - 1)
    most = max(int(x.rsplit(".", 1)[1]) for r in rows for x in r[2:] if "." in x)
    for x, name, place in ((330, own["ends"][0], rows[0][2].split(".")[0]), (1500, own["ends"][1], rows[0][3].split(".")[0])):
        d.rounded_rectangle((x, 160, x + 90, 210 + 110 * (most - 1) + 50), 12, outline=ink, width=4)
        d.text((x + 45, 90), f"{name}: {place}", font=big, fill=ink, anchor="mm")
        for k in range(most):
            d.text((x + 45, 210 + 110 * k), str(k + 1), font=big, fill=ink, anchor="mm")
    pair = [r for r in own["rows"]]
    for i, (what, colour, a, b) in enumerate(pair):
        y, z, mid = at(a), at(b), (at(pair[0][2]) + at(pair[-1][2])) / 2
        points, half = [(420, y), (520, y)], (at(pair[-1][2]) - at(pair[0][2])) / 2
        for t in np.linspace(0, 1, 400):
            x = 520 + 880 * t
            swing = half * math.cos(math.pi * 10 * t) * min(1, .35 + .65 * abs(2 * t - 1) ** 6) if own["turns"] else y - mid
            points.append((x, mid + (-swing if y < mid else swing)))
        d.line(points + [(1400, z), (1500, z)], fill=shade[colour], width=9, joint="curve")
        d.text((300, y), f"{what}, {colour}", font=small, fill=ink, anchor="rm")
        d.text((1610, z), f"{what}, {colour}", font=small, fill=ink, anchor="lm")
    if beside:
        what, colour, a, b = beside["rows"][0]
        y = at(a)
        d.line([(1500, y), (1180, y), (1180, y + 110)], fill=shade[colour], width=9, joint="curve")
        d.text((1610, y), f"{what}, {colour}", font=small, fill=ink, anchor="lm")
        d.text((1150, y + 110), f"to the {beside['ends'][1].split(',')[0]}, {beside['mm']} mm", font=small, fill=ink, anchor="rm")
        d.text((300, y), "stays empty", font=small, fill=(156, 149, 158), anchor="rm")
    d.text((960, 100), f"{own['mm']} mm" + (f", {own['turns']} turns in 100 mm" if own["turns"] else ""), font=big, fill=(45, 110, 200), anchor="mm")
    for x, side in ((375, 2), (1545, 3)):               # the plug from behind: housing, latch, a hole for each contact, pin 1 on the left
        colour, pitch = {int(r[side].rsplit(".", 1)[1]): r[1] for r in rows if "." in r[side] and (side == 3 or r in own["rows"])}, 90
        if beside and side == 3:
            colour |= {int(r[2].rsplit(".", 1)[1]): r[1] for r in beside["rows"]}
        half = pitch * most / 2 + 25
        d.rounded_rectangle((x - half, 730, x + half, 850), 8, outline=ink, width=4)
        d.rounded_rectangle((x - half * .45, 700, x + half * .45, 730), 6, outline=ink, width=4)
        for k in range(1, most + 1):
            y0 = x + pitch * (k - (most + 1) / 2)
            d.rectangle((y0 - 30, 755, y0 + 30, 825), outline=ink, width=3)
            if k in colour:
                d.ellipse((y0 - 22, 768, y0 + 22, 812), fill=shade[colour[k]])
            d.text((y0, 885), str(k), font=small, fill=ink, anchor="mm")
        d.text((x, 670), "latch", font=small, fill=(156, 149, 158), anchor="mm")
    d.text((960, 775), "Each plug as you hold it:", font=small, fill=ink, anchor="mm")
    d.text((960, 815), "wires towards you, latch up", font=small, fill=ink, anchor="mm")
    img.save(to)


def keep(new, to):
    """The new picture in its place, but only if one sees a difference: Fusion never draws the same view twice to the last shade, and git would keep both."""
    from PIL import Image
    if to.is_file():
        a, b = (np.asarray(Image.open(f).convert("RGB")).astype(int) for f in (new, to))
        if a.shape == b.shape and (np.abs(a - b).max(axis=2) > 32).sum() < 30:     # two drawings of one view: no pixel by more than 15
            return
    to.write_bytes(new.read_bytes())


def table(head, rows):
    return ["| " + " | ".join(head) + " |", "|" + " --- |" * len(head), *("| " + " | ".join(str(c) for c in r) + " |" for r in rows), ""]


def drawn_here(shown, folder):
    """The pictures drawn by CAD/manual_draw.py: those again of which a shape or the view changed."""
    import manual_draw
    folder.mkdir(parents=True, exist_ok=True)
    for p in shown:
        to, cam = folder / (p["name"] + ".png"), camera(p)
        key = hashlib.md5(repr((steady(cam["direction"], .001), steady(cam["target_mm"], .1), steady(cam["extents"], .1), sorted(p["blue"]), [(n, steady(p["new"].get(n, np.zeros(3))), outlines(n)) for n in [*p["old"], *p["new"]]])).encode()).hexdigest()
        said = folder / (p["name"] + ".key")
        if not to.is_file() or not said.is_file() or said.read_text(encoding="utf-8") != key:
            manual_draw.draw(p, cam, SIZE, to)
            said.write_text(key, encoding="utf-8")


def page(draft=None):
    """docs/manual: a page for each sub-assembly, the cables, the rules, and a front page. A draft has its pictures from CAD/manual_draw.py and goes to out/making/draft."""
    import manual_annotate
    raw, to = (OUT / "drawn", solids.REPO / "out" / "making" / "draft") if draft else (OUT, DOCS)
    if not draft and (not (OUT / "drawn.json").is_file() or json.loads((OUT / "drawn.json").read_text(encoding="utf-8")) != mark()):
        raise SystemExit("the pictures are not those of the model as it is now: python CAD/manual.py model, then Fusion (the head of this file says how)")
    to.mkdir(parents=True, exist_ok=True)
    shown, ready = pictures(), OUT / "ready.png"
    if draft:
        drawn_here(shown, raw)
    drawn = dict(size=SIZE, views=[dict(name=p["name"], camera=camera(p)) for p in shown]) if draft else json.loads((OUT / "views.json").read_text(encoding="utf-8"))
    for p, v in zip(shown, drawn["views"]):
        v["labels"] = p["labels"] = labels(p, raw / (p["name"] + ".png"))
    (OUT / "labelled.json").write_text(json.dumps(drawn, indent=1), encoding="utf-8")
    for p in shown:
        manual_annotate.main(OUT / "labelled.json", p["name"], raw / (p["name"] + ".png"), ready)
        if p["lines"]:
            over(ready, p, json.loads((raw / (p["name"] + ".png.json")).read_text(encoding="utf-8")))
        keep(ready, to / (p["name"] + ".png"))
    colour_key(ready)
    keep(ready, to / "wire-colours.png")

    titles = list(dict.fromkeys(p["page"] for p in records()))
    each = {t: [p for p in records() if p["page"] == t] for t in titles}
    file = lambda t: f"{each[t][0]['number']:02d}-{anchor(t)}.md"
    texts = {file(t): chapter(t, each[t]) for t in titles}
    texts["cables.md"] = cable_chapter(to, ready)
    texts["rules.md"] = ["# Rules", "", "[All pages](README.md)", "", "What holds at every step. Each step names those it needs most.", ""]
    for n, t in order._order()["always"].items():
        texts["rules.md"] += [f"## {n}", "", f"{order.words(t)}.", ""]
    whole = next(p for p in reversed(shown) if p["page"] == titles[1])
    texts["README.md"] = ["# OpenMechArm assembly manual", "", f"<!-- written by CAD/manual.py from arm/order.toml: change it there. Its pictures are of the model {mark()} -->", "",
                          f"![The base with its joint]({whole['name']}.png)", "", *(f"{q}\n" for q in FRONT),
                          *table(["Page", "Steps"], [(f"[{t}]({file(t)})", f"{each[t][0]['number']} to {each[t][-1]['number']}") for t in titles]),
                          "- [Cables](cables.md): how each is made and measured, before the arm is begun", "- [Rules](rules.md): what holds at every step", ""]
    every = "\n".join("\n".join(t) for t in texts.values())
    for old in [*to.glob("*.png"), *to.glob("*.md")]:
        if f"({old.name})" not in every and old.name != "README.md":
            old.unlink()
    for name, t in texts.items():
        (to / name).write_text("\n".join(t).rstrip("\n") + "\n", encoding="utf-8")
    print(f"{to.relative_to(solids.REPO).as_posix()}: {len(records())} steps on {len(titles)} pages, {len(shown)} pictures, {sum(f.stat().st_size for f in to.iterdir()) / 1e6:.1f} MB")


FRONT = ["In the pictures, blue is what a step adds, drawn apart along the way it goes in. Grey is there already.",
         "**The joints** are J1 at the base, J2 the shoulder, J3 the elbow, and J4, J5 and J6 in the wrist. J1 is the first from the bench. What a joint turns belongs to the next: J1 turns the shoulder bracket, J2 the upper arm, J3 the forearm, "
         "J4 wrist bracket 1, J5 wrist bracket 2, J6 the tool flange.",
         "**Sides:** the arm looks to the front in its zero pose, stretched out forward. Left and right are the arm's own.",
         "**The steps have one numbering** through all pages. Each step's screws lie ready in a bag with its number. Read a step to its end before you begin it, and first of all [the rules](rules.md).",
         "**Cables:** each kind of signal has its colour, in the pictures and, where it can be bought, on the wire."]
WIRES = ("In the pictures each cable is a line in the colour of its signal, from a dot to a ring; a cable is named by where it goes. A ring or dot with a point in it leaves the picture there, through a joint. "
         "\"Comes later\" stands at what a later step fits, \"connected later\" at what is there already: until then the cable's end waits.")


def chapter(title, steps):
    """One page: what to print, the parts, the hardware and the tools of these steps, their cables, then step by step."""
    import bom
    list_, all_, kits = {r["sku"]: r for r in bom.lines()}, order._order(), bags()
    files = {q["name"]: q["step"] for q in tomllib.loads((solids.REPO / "arm" / "arm.toml").read_text(encoding="utf-8"))["part"]}
    fresh = [n for p in steps for n in dict.fromkeys([*(m for m in p["adds"] if m in things()), *(n for n in p["new"] if order.like(n, p["step"].get("shows", {})))])]
    named, uses, tools, hard = {}, Counter(), [], Counter()
    for n in dict.fromkeys(n for n in fresh if not n.startswith(("screws", "bench top", "wires"))):
        key = files.get(n)
        found = [(len(w), sku) for sku, r in list_.items() for w in bom.drawn_as(r) if (w == f"{key}.step" if key else n.startswith(w))]
        if key and not found:                       # four alike share the first one's file
            found = [(1, sku) for sku, r in list_.items() if any(w.rsplit("-", 1)[0] == key.rsplit("-", 1)[0] for w in bom.drawn_as(r))]
        sku = solids.joints()[n]["spec"]["sku"] if n in solids.joints() else max(found)[1] if found else next((sku for begins, sku in NOT_BY_NAME.items() if re.match(begins, n)), None)
        if sku is None:
            raise SystemExit(f"{n}: no line of BOM.csv has it")
        named.setdefault(sku, []).append(n)
    parts = {sku: min(int(list_[sku]["on the arm"]) or int(list_[sku]["to buy"]), sum(not any(n.startswith(m + ",") for m in names) for n in names)) for sku, names in named.items()}      # "fixed camera, lens" is a piece of the "fixed camera"
    for p in steps:
        uses.update(p["step"].get("uses", {}))
        tools += p["step"].get("tools", []) + [t for r in p["step"].get("mind", []) for t in all_["rule_tools"].get(r, [])]
        for size, long, grade, n, _, how in kits.get(p["number"], []):
            hard[size, long, grade] += n
            tools += ["BLD-KEYS"] + (["BLD-GLUE"] if how.get("glue") else []) + ([] if "nm" not in how else ["BLD-TORQUE-DRIVER"] if how["nm"] <= 3 else ["BLD-TORQUE-WRENCH"])
    if missing := [k for k in [*uses, *tools] if k not in list_]:
        raise SystemExit(f"not in BOM.csv: {missing}")
    line = lambda sku: list_[sku]["what it is"]
    parts = {sku: n for sku, n in parts.items() if n}                       # the hotend's tool is not on the parts list any more
    printed = {k: n for k, n in parts.items() if k.startswith("PRT")}
    parts.pop("BRD-TIE", None)                      # few of them are drawn: the steps count them
    uses.update({k: n for k, n in parts.items() if k.startswith("PLG")})
    made = {k: n for k, n in parts.items() if k not in printed and k not in uses}
    out = [f"# {title}", "", "[All pages](README.md) · [Rules](rules.md) · [Cables](cables.md)", ""]
    if printed:
        out += ["## What to print", "", *table(["Part", "Quantity", "How"], [(line(k), printed[k], list_[k]["note"]) for k in printed])]
    alike = Counter()
    for k, n in made.items():
        alike[line(k), {"buy": "bought"}.get(list_[k]["how"], list_[k]["how"])] += n
    if made:
        out += ["## Parts", "", *table(["Part", "Quantity", "How"], [(what, n, how) for (what, how), n in alike.items()])]
    if hard or uses:
        out += ["## Hardware", "", *table(["Name", "Quantity"], [(f"{size} x {long} socket head cap screw" + (f", class {grade}" if grade != "any" else ""), n) for (size, long, grade), n in sorted(hard.items())] + [(line(k), n) for k, n in uses.items()])]
    if tools:
        out += ["## Tools", "", *(f"- {line(k)}" for k in dict.fromkeys(tools)), ""]
    if laid := [n for p in steps for x in p["lines"] if x["laid"] for n in x["names"]]:
        own = [harness.harness()[n] | dict(said=[harness.words([n], side) for side in (0, 1)]) for n in laid]
        out += ["## Cables", "", *table(["Cable", "Signal", "From", "To", "Cut to"],
                [(k["name"], k["signal"], *(said + (f" ({at})" if at else "") for said, at in k["said"]), f"{k['mm']} mm" if k["mm"] else "measured in place") for k in own])]
    if any(p["lines"] for p in steps):
        out += [WIRES, "", "![What the colours mean](wire-colours.png)", ""]
    section = None
    for p in steps:
        i, step = p["number"], p["step"]            # one numbering: that of arm/order.toml, which the bags have too
        if p["section"] != section:
            section = p["section"]
            out += [f"## {section}", ""] if section else []
        out += [f"### Step {i}", "", *([*told(p), ""] if p["lines"] else []), f"{order.words(step['do'])}.", ""]
        if step.get("note"):
            out += [f"{order.words(step['note'])}.", ""]
        if i in kits:
            out += [f"**Bag {i}**", ""]
            alike = {}
            for size, long, _, n, what, how in kits[i]:
                alike.setdefault((size, long), {}).setdefault(order.tight(how["of"]), []).append((n, what))
            for (size, long), hows in sorted(alike.items()):
                for how, rows in hows.items():
                    what = dict.fromkeys(what for _, what in rows if len(hows) > 1 or what in WHATS)
                    out += [f"- {sum(n for n, _ in rows)}x {size} x {long}" + "".join(f", {w}" for w in what) + f": {how}."]
            out += [""]
        if step.get("mind"):
            out += [rule(step["mind"]), ""]
        if "see" in step:
            out += [f"![Step {i}]({p['name']}.png)", "", f"*Seen {side(step)}." + (" Some of what is there already is left out." if {"only", "without"} & {*step} else "") + "*", ""]
    return out


WHATS = {what for _, _, _, what, _ in fasteners.OTHERS}


@lru_cache
def bags():
    """What is in each step's bag: {step: [(size, length, class, how many, what for, how it is tightened)]}."""
    out, known = {}, list(fit.everything()[0])
    for p in records():
        now = {*p["step"].get("screws", []), *p["adds"]}
        for size, long, _, grade, count, what, key in fasteners.listed():
            if key in now:
                of = what if what in WHATS else key
                t = order._order()["tight"].get(order.like(of, order._order()["tight"]))
                if t is None:
                    raise SystemExit(f"arm/order.toml says under [tight] nothing for: {of}")
                out.setdefault(p["number"], []).append((size, long, grade, count, what, t | dict(of=of)))
    return out


def rule(names):
    return "Mind: " + ", ".join(f"[{n}](rules.md#{anchor(n)})" for n in names) + "." if names else ""


def cable_chapter(to, ready):
    """How each cable is made, one after the other."""
    import bom
    list_, all_, out = {r["sku"]: r for r in bom.lines()}, order._order(), ["# Cables", "", "[All pages](README.md) · [Rules](rules.md)", ""]
    uses, tools = Counter(), []
    for c in all_["cable"]:
        uses.update(c.get("uses", {}))
        tools += c.get("tools", [])
    out += ["## Hardware", "", *table(["Name", "Quantity"], [(list_[k]["what it is"], n) for k, n in uses.items()]), "## Tools", "", *(f"- {list_[k]['what it is']}" for k in dict.fromkeys(tools)), ""]
    for c in all_["cable"]:
        own, _, numbers_ = cable(c)
        file = "cable-" + "-".join(re.sub(r"[^a-z0-9]+", " ", c["name"].lower()).split()) + ".png"
        cable_picture(c, ready)
        keep(ready, to / file)
        out += [f"## {c['name']}", "", f"From the {own['ends'][0]} to {own['ends'][1]}, {own['kind']}.", "", f"![{c['name']}, pin by pin]({file})", "",
                *(f"{i}. {order.words(t, **numbers_)}." for i, t in enumerate(c["do"], 1)), "", rule(c.get("mind")), ""]
    return out


def side(step):
    """Where the eye is, in words. The arm looks along X, Y is its left."""
    see = step["see"]
    if see[2] > 3 * math.hypot(*see[:2]):
        return "from above, the front of the arm at the top"
    if see[2] < 0:
        return "from below" + (": the part lies turned over" if "turned" in step else "")
    ahead, left = see[0] / math.hypot(*see[:2]), see[1] / math.hypot(*see[:2])
    return "from the " + " and the ".join((["front" if ahead > 0 else "rear"] if abs(ahead) > .38 else []) + (["left" if left > 0 else "right"] if abs(left) > .38 else []))


def anchor(title):
    """GitHub's own link to a heading."""
    return re.sub(r"[^\w\- ]", "", title.lower()).replace(" ", "-")

# ---------------------------------------------------------------- the check

def legs(way):
    """A way as arm/order.toml has it, one straight line or several one after the other, the last bit of it first: a list of vectors."""
    return [np.array(leg, float) for leg in (way if way and isinstance(way[0], list) else [way])]


@lru_cache(maxsize=None)
def solid(name):
    """A thing's solids for the check: our own boards and printed parts as they are drawn, the joints as plain cylinders, as their maker's model takes minutes for every
    part that lies against it. Nothing for a name that is only one of the boxes a printed part has in arm/bought.toml. A room that is kept free for plugs stands for them."""
    if name in solids.joints() or ", room for" in name:
        return fit.everything()[0][name]
    shape = things().get(name, [])
    return solids.pieces(solids.own_board(dict(board=shape))) if isinstance(shape, tuple) else shape


@lru_cache(maxsize=None)
def boxes(name):
    """The boxes round a thing's solids: a row for each, its low and its high corner."""
    out = []
    for piece in solid(name):
        b = fit._box(piece)
        lo, hi = (None, None) if b.IsVoid() else (b.CornerMin(), b.CornerMax())
        out.append([np.inf] * 3 + [-np.inf] * 3 if lo is None else [lo.X(), lo.Y(), lo.Z(), hi.X(), hi.Y(), hi.Z()])
    return np.array(out).reshape(-1, 6)


def way_in(name, way, others):
    """What a thing meets on its last 300 mm, in words. `others`: names."""
    pieces, mine = solid(name), boxes(name)
    theirs, whose = np.concatenate([np.empty((0, 6)), *[boxes(n) for n in others]]), [(n, s) for n in others for s in solid(n)]

    def shared(off):
        """What it shares with what is there when it is so far off its place: (its piece, the other) -> mm³."""
        low, high = (mine[:, None, :3] + off < theirs[None, :, 3:]).all(2), (mine[:, None, 3:] + off > theirs[None, :, :3]).all(2)
        return {(i, k): solids.common(solids.moved(pieces[i], tuple(off)) if off.any() else pieces[i], whose[k][1]) for i, k in zip(*np.nonzero(low & high))}
    sits, off, gone = shared(np.zeros(3)), np.zeros(3), 0.0             # a plug is in its socket: what it shares with it there does not count, but may not grow
    for i, leg in enumerate(legs(way), 1):
        long = np.linalg.norm(leg)
        end = max(long, AWAY - gone) if i == len(legs(way)) else long
        for far in [*np.arange(1, min(end, 40), 1.5), *np.arange(40, end + 1, 5)]:
            if found := sorted({whose[k][0] for (p, k), v in shared(off + far * leg / long).items() if v > sits.get((p, k), 0) + .3}):
                return f"{name}: {gone + far:.0f} mm before its place it meets {', '.join(found)}"
        off, gone = off + leg, gone + long
    return None


def bends(name):
    return solids.bought_items.is_wire(name) or name.startswith("cable tie") or ", wires" in name


def check(only=(), pictures_too=True):
    """Every part moved in along its way, past what is there then. A part without a way fails too, or a new one would be passed over. `only`: just these steps."""
    known, bad, done, open_ = tuple(fit.everything()[0]), [], 0, []
    units, drawn = {}, set(solids.parts())
    moves = lambda n: solid(n) and ", room for" not in n and not bends(n)
    fits = {s["name"] for f in (FITTED, OTHER) for s, _ in solids.bought(f)} | drawn | set(solids.joints())
    for number, step in enumerate(order.steps(), 1):
        unit, look = units.setdefault(step.get("apart", "arm"), []), not only or number in only
        way = step.get("way", {}) | step.get("shows", {})
        now, aside = [n for n in order._names(step, known) if n in fits], order._names(dict(adds=step.get("aside", [])), known)
        if lost := [n for n in aside if n not in fits]:
            raise SystemExit(f"arm/order.toml, step {number}, aside: nothing is called {', '.join(lost)}")
        held = [n for n in things() if n.startswith(("holder of", "bench strip")) and order.like(n, step.get("shows", {}))]
        comes = {n: [n] for n in now + held if moves(n)} | {t: units.pop(t) for t in step.get("takes", [])}
        later = lambda n: list(way).index(k) if (k := order.like(n, way)) else -1
        there = unit + [n for n in now if n not in comes and not bends(n) and ", room for" not in n]
        for n in sorted(comes, key=later):                                  # one after the other, as the step lists their ways
            if look and (k := order.like(n, way)):
                before = [m for m in there + [m for t in comes if later(t) < later(n) for m in comes[t]] if m not in aside]
                bad += [f"step {number}, {w}" for m in comes[n] if moves(m) and (w := way_in(m, way[k], before))]
                done += 1
            elif look and (n not in now[:1] or drawn & set(unit)):           # what a unit begins with comes to nothing
                open_.append(f"{number} {n}")
        unit += [m for n in comes for m in comes[n]] + [n for n in now if n not in comes]
    print(f"Brought to their place past what is there: {done} parts and units" + (f", {len(bad)} of them cannot" if bad else ", all free"))
    bad += [f"step {n}: no way written for it in arm/order.toml" for n in open_]
    if pictures_too:
        page_ = DOCS / "README.md"
        if not page_.is_file() or mark() not in page_.read_text(encoding="utf-8"):
            bad.append("docs/manual shows an older model: draw its pictures again (docs/making.md)")
    for b in bad:
        print("FAIL ", b)
    print("Verdict:", "FAIL" if bad else "pass")
    return 1 if bad else 0


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    what = sys.argv[1] if len(sys.argv) > 1 else "check"
    ways = lambda: (0 if harness.check() else 1) | check([int(a) for a in sys.argv[2:] if a.isdigit()], pictures_too=False)
    return dict(model=model, page=page, draft=lambda: page(draft=True), ways=ways, check=check)[what]() or 0


if __name__ == "__main__":
    raise SystemExit(main())
