"""The assembly manual, made from the order of assembly (arm/order.toml): the model for its pictures, the pictures' views, and the page.

  python CAD/manual.py model      writes what Fusion needs: the arm as it is drawn now in one STEP file, each thing under its name, and the list of views (out/making/manual)
  (in Fusion)                     CAD/cam_fusion.py, run("pictures", "manual") until it says "finished", then run("close", "manual")
  python CAD/manual.py page       labels the pictures and writes docs/manual/README.md with them. The text: arm/order.toml, what to buy and print: BOM.csv, the cables: arm/cables.toml
  python CAD/manual.py check 20 21      only whether the parts of these steps get to their place, and which have no way yet
  python CAD/manual.py check      can each part be brought to its place past what is already there, does each bench screw meet a thread, and are the pictures those of the arm as it is drawn now?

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
import order
import solids
from screws import HEAD_HIGH

sys.path[:0] = [str(solids.CAD / "bought"), str(solids.REPO / "arm"), str(solids.REPO / "tools")]
import placing
import write_steps

OUT = solids.REPO / "out" / "making" / "manual"
DOCS = solids.REPO / "docs" / "manual"
FITTED = ("boards",)                    # the arm as it is to be built: with our own boards
SIZE = [1920, 1440]                     # as in the OpenTrickler manual
KEYS = {2.5: 2.0, 3.0: 2.5, 8.0: 6.0}   # mm, the hex key by the screw's thread
AWAY = 300.0                            # mm: from so far off a part is brought in
BENCH = 30.0                            # mm, the bench top's thickness (assumed, BOM.csv)
CLOSE = 2.6                             # a picture is at most so many times as wide as what the step adds ...
LEAST = 150.0                           # ... but shows this much, mm
NOT_BY_NAME = {"holder of the touch probe, post": "MET-PROBE-POST", "bench strip": "MET-BENCH-STRIP"}      # drawn here under names BOM.csv does not know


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
def strips():
    """The steel strips under the bench, each where its two threads meet two of the base plate's screws: [solid], and the screws that meet none."""
    from dims import BENCH_STRIP, HOLD_DOWN_NEAR
    drawn, left, out = solids.step(solids.CAD / "rack" / "bench-strip.step"), [tuple(np.round(r[0][:2], 1)) for r in screws()["base to bench"]["rods"][::2]], []
    for x, y in sorted(left):
        if (x, y) in left and (other := (x + 2 * HOLD_DOWN_NEAR, y)) in left:
            left = [p for p in left if p not in ((x, y), other)]
            out.append(solids.moved(drawn, (x + HOLD_DOWN_NEAR, y, -BENCH - BENCH_STRIP[2])))
    return out, left


@lru_cache
def things():
    """All that can be drawn: name -> its solids, or for one of our own boards and printed parts (which, where, how it lies). A printed part that arm/bought.toml knows as
    several boxes has the name of the one that shows it. Rooms that are only kept free are not there."""
    import room
    out = {n: [s] for n, s in solids.parts().items()} | {n: joint_model(j) for n, j in solids.joints().items() if n == "J1"}
    for s, pieces in solids.bought(FITTED):
        if ", room for" in s["name"] or "board" in s and not s.get("shown"):
            continue
        out[s["name"]] = tuple(s["board"]) if "board" in s else pieces
    out |= {f"screws, {n}": [screw(g["rods"][i], g["rods"][i + 1]) for i in range(0, len(g["rods"]), 2)] for n, g in screws().items()}
    out |= {n: [s] for n, s in room.holders() if "screw" not in n} | {f"bench strip {i}": [s] for i, s in enumerate(strips()[0], 1)}
    return out | {"bench top": [solids.box([-165, -165, -BENCH], [165, 165, 0])]}      # a piece of it


@lru_cache
def pictures():
    """The steps that have a picture, each with what is there before it (`old`), what it adds (`new`: name -> how far apart it is drawn) and its screws."""
    known, units, out, section = tuple(fit.everything()[0]), {}, [], None
    draw = things()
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
        section = step.get("section", section if "see" in step else None)
        if "see" in step:
            blue = [n for n in (new | shows) if n != "bench top" and (unit or order.like(n, way) or n.startswith("screws"))]       # what a unit begins with comes to nothing
            out.append(dict(blue=blue, number=number, step=step, section=section, old=list(unit), new=new | shows, screws=held))
        if out:                                                             # what hangs under the bench before the first picture is not drawn
            unit += [n for n in new if n not in unit] + [n for n in shows if n.startswith(("holder", "bench"))]
    for p in out:
        p["name"] = f"{p['number']:02d}-" + "-".join("".join(c if c.isalnum() else " " for c in p["step"]["do"].lower()).split()[:5])
    return out


# ---------------------------------------------------------------- for Fusion

@lru_cache
def corners(name):
    """The corners of a thing's box where it is on the arm, mm."""
    shape = things()[name]
    if isinstance(shape, tuple):
        shape = [solids.own_board(dict(board=shape))]
    box = fit._box(write_steps.compound(shape))
    a, b = box.CornerMin(), box.CornerMax()
    return np.array([[x, y, z] for x in (a.X(), b.X()) for y in (a.Y(), b.Y()) for z in (a.Z(), b.Z())])


def camera(p):
    """The view's camera: from the step's side, near enough to see what it adds."""
    d = np.array(p["step"]["see"], float)
    d, z = d / np.linalg.norm(d), np.array([0, 0, 1.0 if d[2] >= 0 else -1.0])
    right = np.cross(z, d) / np.linalg.norm(np.cross(z, d))
    up = np.cross(d, right)
    flat = lambda q: np.column_stack([q @ right, q @ up])
    new = np.concatenate([flat(c) for n, w in p["new"].items() for c in (corners(n), corners(n) + w)])
    every = np.concatenate([new, *[flat(corners(n)) for n in p["old"]]])
    tall = lambda q: max(np.ptp(q[:, 1]), np.ptp(q[:, 0]) * SIZE[1] / SIZE[0])
    whole, near = tall(every) / .7, max(CLOSE * tall(new), LEAST)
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
    said, draw = hashlib.md5(), things()
    for n in sorted({n for p in pictures() for n in [*p["old"], *p["new"]]}):
        shape = draw[n]
        said.update(repr((n, [outline(s) for s in ([solids.own_board(dict(board=shape))] if isinstance(shape, tuple) else shape)])).encode())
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


def cable(c):
    """What a cable is made of: its ends, its pins with the colour of each wire, its lengths. From arm/cables.toml, arm/wiring.toml and BOM.csv."""
    import bom
    import bought
    import cables
    import wiring
    text, wires, items = cables.load(), wiring.load(), bought.shapes(FITTED)
    there, every = cables.places(text, cables.sorts(text, lambda *_: None)), {x["name"]: x for x in text["cable"]}

    def one(name):
        k = every[name]
        w = next(w for w in wiring.lines(wires, fitted=FITTED) if w["name"] == k["line"])
        mm = next(mm for a, b, mm in wiring.pieces(w, wires, items) if [a, b] == k["ends"])
        rows = []
        for a, b in k["wires"]:
            what = cables.pin(there, k["ends"][0], a)[2] if "reference" not in k["line"] else "CAN reference"
            colour = [r["what it is"].rsplit(", ", 1)[1] for r in bom.lines() if f"wire: {w['kind']}" in r["drawn as"] and what in r["where it goes"]]
            if len(colour) != 1:
                raise SystemExit(f"{name}: BOM.csv has {len(colour)} colours for {what}")
            rows.append((what, colour[0], a, b))
        return dict(ends=k["ends"], rows=rows, mm=math.ceil(mm / 10) * 10, turns=w.get("turns"), kind=w["kind"])

    own = one(c["name"])
    beside = one(c["with"]) if "with" in c else None
    return own, beside, dict(cut=own["mm"], more=math.ceil(own["mm"] * 1.05 / 10) * 10, **({"with": beside["mm"]} if beside else {}))


def cable_picture(c, to):
    """Which pin goes to which: drawn as a plan, with the wires' colours. Below, each plug as the builder holds it: wires towards the eye, latch up."""
    import manual_annotate as ma
    from PIL import Image, ImageDraw
    own, beside, _ = cable(c)
    img = Image.new("RGB", (1920, 960), ma.BG)
    d, big, small, ink = ImageDraw.Draw(img), ma.font(38), ma.font(30), (45, 48, 52)
    shade = dict(yellow=(238, 190, 30), green=(60, 160, 80), black=(40, 40, 40), white=(205, 205, 205), grey=(140, 140, 140), blue=(50, 110, 200), purple=(130, 80, 170), red=(210, 50, 45), orange=(235, 130, 40), brown=(125, 80, 45))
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


def page():
    import bom
    import manual_annotate
    if not (OUT / "drawn.json").is_file() or json.loads((OUT / "drawn.json").read_text(encoding="utf-8")) != mark():
        raise SystemExit("the pictures are not those of the model as it is now: python CAD/manual.py model, then Fusion (the head of this file says how)")
    list_, all_ = {r["sku"]: r for r in bom.lines()}, order._order()
    DOCS.mkdir(parents=True, exist_ok=True)
    shown, chapters = pictures(), []
    drawn = json.loads((OUT / "views.json").read_text(encoding="utf-8"))
    for p, v in zip(shown, drawn["views"]):
        v["labels"] = labels(p, OUT / (p["name"] + ".png"))
    (OUT / "labelled.json").write_text(json.dumps(drawn, indent=1), encoding="utf-8")
    ready = OUT / "ready.png"
    for p in shown:
        manual_annotate.main(OUT / "labelled.json", p["name"], OUT / (p["name"] + ".png"), ready)
        keep(ready, DOCS / (p["name"] + ".png"))

    # what goes in: by the names of the drawn things, the screws by their bags, the rest as the steps name it
    names = [n for p in shown for n in p["new"] if not n.startswith(("screws", "bench top", "wires"))]
    files = {q["name"]: q["step"] for q in tomllib.loads((solids.REPO / "arm" / "arm.toml").read_text(encoding="utf-8"))["part"]}
    parts = Counter()
    for n in dict.fromkeys(names):
        key = files.get(n)
        found = [(len(w), sku) for sku, r in list_.items() for w in bom.drawn_as(r) if (w == f"{key}.step" if key else n.startswith(w))]
        if key and not found:                       # four alike share the first one's file
            found = [(1, sku) for sku, r in list_.items() if any(w.rsplit("-", 1)[0] == key.rsplit("-", 1)[0] for w in bom.drawn_as(r))]
        sku = solids.joints()[n]["spec"]["sku"] if n in solids.joints() else max(found)[1] if found else NOT_BY_NAME.get(re.sub(r" \d+$", "", n))
        if sku is None:
            raise SystemExit(f"{n}: no line of BOM.csv has it")
        parts[sku] += 1
    uses, tools, bags, kits = Counter(), [], Counter(), {i: bag for i, _, bag in fasteners.kits()[0]}
    for c in all_["cable"]:
        uses.update(c.get("uses", {}))
        tools += c.get("tools", [])
    for p in shown:
        uses.update(p["step"].get("uses", {}))
        tools += p["step"].get("tools", [])
        bags.update(kits.get(p["number"], {}))
        for n in p["screws"]:
            t = all_["tight"].get(order.like(n, all_["tight"]))
            if t is None:
                raise SystemExit(f"arm/order.toml says under [tight] nothing for: {n}")
            tools += ["BLD-KEYS"] + (["BLD-GLUE"] if t["glue"] else []) + ([] if "nm" not in t else ["BLD-TORQUE-DRIVER"] if t["nm"] <= 3 else ["BLD-TORQUE-WRENCH"])
    if missing := [k for k in [*uses, *tools] if k not in list_]:
        raise SystemExit(f"not in BOM.csv: {missing}")
    line = lambda sku: list_[sku]["what it is"]
    printed = {k: n for k, n in parts.items() if k.startswith("PRT")}
    uses.update({k: n for k, n in parts.items() if k.startswith("PLG")})
    made = {k: n for k, n in parts.items() if k not in printed and k not in uses}
    out = ["# OpenMechArm assembly manual", "", f"<!-- written by CAD/manual.py from arm/order.toml: change it there. Its pictures are of the model {mark()} -->", "",
           f"![The base with its joint]({shown[-1]['name']}.png)", "",
           "**A sample: the base up to its joint, and one cable.** In the pictures, blue is what a step adds, drawn apart along the way it goes in.", "",
           "## What to print", "", *table(["Part", "Quantity", "How"], [(line(k), printed[k], list_[k]["note"]) for k in printed]),
           "## Parts", "", *table(["Part", "Quantity", "How"], [(line(k), n, {"buy": "bought"}.get(list_[k]["how"], list_[k]["how"])) for k, n in made.items()]),
           "## Hardware", "", *table(["Name", "Quantity"], [(f"{size} x {long} socket head cap screw" + (f", class {grade}" if grade != "any" else ""), n) for (size, long, _, grade), n in sorted(bags.items())] + [(line(k), n) for k, n in uses.items()]),
           "## Tools", "", *(f"- {line(k)}" for k in dict.fromkeys(tools)), ""]

    minded = []
    rule = lambda names: "Mind: " + ", ".join(f"[{n}](#{anchor(n)})" for n in names) + "." if names else ""
    out += ["## Cables", ""]
    for c in all_["cable"]:
        own, _, numbers_ = cable(c)
        file = "cable-" + "-".join(re.sub(r"[^a-z0-9]+", " ", c["name"].lower()).split()) + ".png"
        cable_picture(c, ready)
        keep(ready, DOCS / file)
        minded += c.get("mind", [])
        out += [f"### {c['name']}", "", f"From the {own['ends'][0]} to {own['ends'][1]}, {own['kind']}.", "", f"![{c['name']}, pin by pin]({file})", "",
                *(f"{i}. {t.format(**numbers_)}." for i, t in enumerate(c["do"], 1)), "", rule(c.get("mind")), ""]
    section, last = None, shown[0]["number"] - 1
    for p in shown:
        i = p["number"]                         # one numbering: that of arm/order.toml, which the bags have too
        if i != last + 1:
            out += [f"*Steps {last + 1} to {i - 1} are not in this sample: the control board, the Jetson and the cameras' plugs. The pictures after them show them in place.*", ""]
        last = i
        if p["section"] != section:
            section = p["section"]
            out += [f"## {section}", ""]
        bag = kits.get(i, {})
        step = p["step"]
        minded += step.get("mind", [])
        out += [f"### Step {i}", "", f"{step['do']}.", ""]
        if step.get("note"):
            out += [f"{step['note']}.", ""]
        if bag:
            hows = {(screws()[n]["size"], screws()[n]["long"]): order.tight(n) for n in p["screws"]}
            hows |= {(size, long): f"{what}, {order.tight(what)}" for size, long, _, what, held in fasteners.OTHERS if set(held) & set(p["new"])}
            out += [f"**Bag {i}**", "", *(f"- {n}x {size} x {long}: {hows[size, long]}." for (size, long, _, _), n in sorted(bag.items())), ""]
        if step.get("mind"):
            out += [rule(step["mind"]), ""]
        out += [f"![Step {i}]({p['name']}.png)", "", f"*Seen {side(step['see'])}.*", ""]
    out += ["## Rules", ""]
    for n in dict.fromkeys(minded):
        out += [f"### {n}", "", f"{all_['always'][n]}.", ""]
    for old in DOCS.glob("*.png"):
        if f"({old.name})" not in "\n".join(out):
            old.unlink()
    (DOCS / "README.md").write_text("\n".join(out).rstrip("\n") + "\n", encoding="utf-8")
    print(f"docs/manual/README.md: {len(shown)} steps, {len(all_['cable'])} cable, {sum(f.stat().st_size for f in DOCS.iterdir()) / 1e6:.1f} MB")


def side(see):
    """Where the eye is, in words. The arm looks along X, Y is its left."""
    if see[2] < 0:
        return "from below: the part lies turned over"
    ahead, left = see[0] / math.hypot(*see[:2]), see[1] / math.hypot(*see[:2])
    return "from the " + " and the ".join((["front" if ahead > 0 else "rear"] if abs(ahead) > .38 else []) + (["left" if left > 0 else "right"] if abs(left) > .38 else []))


def anchor(title):
    """GitHub's own link to a heading."""
    return re.sub(r"[^\w\- ]", "", title.lower()).replace(" ", "-")

# ---------------------------------------------------------------- the check

def legs(way):
    """A way as arm/order.toml has it, one straight line or several one after the other, the last bit of it first: a list of vectors."""
    return [np.array(leg, float) for leg in (way if way and isinstance(way[0], list) else [way])]


@lru_cache
def solid(name):
    """A thing's solids for the check: our own boards and printed parts as they are drawn, the joints as their maker drew them. Nothing for a name that is only one of the
    boxes a printed part has in arm/bought.toml. A room that is kept free for plugs stands for them."""
    if name in solids.joints():
        return joint_model(solids.joints()[name])
    if ", room for" in name:
        return fit.everything()[0][name]
    shape = things().get(name, [])
    return solids.pieces(solids.own_board(dict(board=shape))) if isinstance(shape, tuple) else shape


@lru_cache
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
    return solids.bought_items.is_wire(name) or name.startswith("cable tie")


def check(only=()):
    """Every part moved in along its way, past what is there then. And the parts that have no way yet. `only`: just these steps, while the ways are being written."""
    known, bad, done, open_ = tuple(fit.everything()[0]), [], 0, []
    units, drawn = {}, set(solids.parts())
    moves = lambda n: solid(n) and ", room for" not in n and not bends(n)
    fits = {s["name"] for s, _ in solids.bought(FITTED)} | drawn | set(solids.joints())
    for number, step in enumerate(order.steps(), 1):
        unit, look = units.setdefault(step.get("apart", "arm"), []), not only or number in only
        way = step.get("way", {}) | step.get("shows", {})
        now, aside = [n for n in order._names(step, known) if n in fits], order._names(dict(adds=step.get("aside", [])), known)
        if lost := [n for n in aside if not solids.bought_items.is_wire(n)]:
            raise SystemExit(f"arm/order.toml, step {number}: only wires can be held aside, not {', '.join(lost)}")
        held = [n for n in things() if n.startswith("holder of") and order.like(n, step.get("shows", {}))]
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
    print(f"No way written for {len(open_)} yet" + (f": {'; '.join(open_)}" if "-v" in sys.argv or only else ""))
    if not only:
        page_ = DOCS / "README.md"
        if not page_.is_file() or mark() not in page_.read_text(encoding="utf-8"):
            bad.append("docs/manual shows an older model: draw its pictures again (docs/making.md)")
        bad += [f"screw of the base to the bench at {x:g}, {y:g}: no thread of a steel strip under it" for x, y in strips()[1]]
    for b in bad:
        print("FAIL ", b)
    print("Verdict:", "FAIL" if bad else "pass")
    return 1 if bad else 0


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    what = sys.argv[1] if len(sys.argv) > 1 else "check"
    if only := [int(a) for a in sys.argv[2:] if a.isdigit()]:
        return check(only)
    return dict(model=model, page=page, check=check)[what]() or 0


if __name__ == "__main__":
    raise SystemExit(main())
