"""A making sheet for each made part: one page that says how it is best made, with pictures of the part as it is drawn.

  python CAD/sheet.py "forearm end wall"      writes out/making/sheets/forearm-end-wall.pdf, and the same page as a picture (.png)

Milled: from what block, how it is held in each clamping, with which tools, what is cut last and what that has to be true to. From CAD/clampings.toml, the simulated
cut (CAD/cam.py check) and docs/making.md, "For the shop drawings".
Printed: how it lies on the bed (CAD/printing.toml), what hangs and needs support, measured here; the material and the note from BOM.csv; the verdict of the checker of the
owner's skill design-for-3dp, which runs in Fusion (CAD/cam_fusion.py, "print").

Nothing is typed here. A part whose simulated cut or whose check in Fusion is not of the part as drawn now gets no sheet, and its old one is taken away.
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
import tomllib
from datetime import date
from functools import lru_cache

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

import cam
import machining
import mill
import solids

sys.path.insert(0, str(solids.REPO / "arm"))
import bom

SHEETS = cam.OUT / "sheets"
DENSITY = {"6061": 2.70, "steel": 7.85}                 # g/cm3
ABS, FILL = 1.05, .8                                    # g/cm3, and what is left of a solid print at the owner's walls and infill (assumed)
NUMBER = ["one", "two", "three", "four"]
SHORT = 20.0                                            # mm, the widest gap a print bridges without a closer look (the checker's own limit)
PAGE, EDGE = (210.0, 297.0), 12.0                       # mm
DARK, GREY, RED, GREEN = "#23272e", "#6b727d", "#b3261e", "#2e7d32"
SAYS = {"face": "mill flat", "adaptive": "rough out", "flat": "finish the floors", "contour3d": "finish the walls", "pocket2d": "slot", "chamfer2d": "bevel"}


class Page:
    """An A4 page measured in mm from its upper left corner."""

    def __init__(self):
        self.figure = plt.figure(figsize=(PAGE[0] / 25.4, PAGE[1] / 25.4))
        self.axes = self.figure.add_axes([0, 0, 1, 1])
        self.axes.set(xlim=(0, PAGE[0]), ylim=(PAGE[1], 0))
        self.axes.axis("off")
        self.pen = self.figure.canvas.get_renderer()

    def wide(self, words, size, weight="normal"):
        t = self.axes.text(0, 0, words, fontsize=size, fontweight=weight)
        w = t.get_window_extent(self.pen).width / self.figure.dpi * 25.4
        t.remove()
        return 1.02 * w

    def text(self, x, y, words, size=8.5, wide=None, colour=DARK, weight="normal", across="left"):
        """Writes from (x, y) down, broken to `wide` mm; returns where the next line would begin."""
        rows = [""]
        for word in words.split():
            longer = f"{rows[-1]} {word}".strip()
            if rows[-1] and wide and self.wide(longer, size, weight) > wide:
                rows.append(word)
            else:
                rows[-1] = longer
        step = size * .3528 * 1.32
        for row in rows:
            self.axes.text(x, y, row, fontsize=size, color=colour, fontweight=weight, ha=across, va="top")
            y += step
        return y

    def title(self, x, y, words, wide):
        self.axes.plot([x, x + wide], [y, y], color=DARK, lw=.8)
        return self.text(x, y + 1.6, words, 9.5, wide, weight="bold") + .8

    def pairs(self, x, y, rows, wide, first=27.0):
        """A list of names and what they are."""
        for name, words, *colour in rows:
            self.text(x, y, name, 8.5, colour=GREY)
            y = self.text(x + first, y, words, 8.5, wide - first, *colour) + .9
        return y

    def picture(self, image, x, y, wide, high):
        """Fits a picture into this room; returns a function from its pixels to the page."""
        k = min(wide / image.shape[1], high / image.shape[0])
        w, h = k * image.shape[1], k * image.shape[0]
        x, y = x + (wide - w) / 2, y + (high - h) / 2
        self.axes.imshow(image, extent=(x, x + w, y + h, y), aspect="auto", interpolation="lanczos", zorder=0)
        self.axes.set(xlim=(0, PAGE[0]), ylim=(PAGE[1], 0))
        return lambda p: (x + k * p[0], y + k * p[1])

    def key(self, x, y, colours):
        for colour, words in colours:
            self.axes.add_patch(plt.Rectangle((x, y + .3), 3.2, 2.4, color=colour, lw=0))
            self.text(x + 4.4, y, words, 7.5, colour=GREY)
            x += 4.4 + self.wide(words, 7.5) + 5
        return y + 4.4


def cropped(image, marks=(), room=8):
    drawn = (image < 250).any(2)
    (a, b), (c, d) = [np.flatnonzero(drawn.any(k))[[0, -1]] + [-room, room + 1] for k in (1, 0)]
    a, c = max(a, 0), max(c, 0)
    return image[a:b, c:d], [(x - c, y - a) for x, y in marks]


def tone(rgb):
    return tuple(v / 255 if max(rgb) > 1 else v for v in rgb)


def size_of(shape):
    p = mill.triangles(shape).reshape(-1, 3)
    return p.min(0), p.max(0)


def by(sizes):
    return " x ".join(f"{v:.4g}" for v in sorted((round(float(v), 1) for v in sizes), reverse=True)) + " mm"


def weighs(grams):
    return f"{grams / 1000:.2f} kg" if grams >= 100 else f"{grams:.0f} g"


def line_of(name):
    """The part's line on the parts list."""
    file = str(cam.step_file(name).relative_to(solids.CAD)).replace("\\", "/")
    return next(x for x in bom.lines() if file in bom.drawn_as(x))


def sentence(words):
    return words[0].upper() + words[1:].rstrip(".") + "."


def drawn_on(name):
    file = cam.step_file(name)
    ask = lambda *what: subprocess.run(["git", *what, "--", str(file)], cwd=solids.REPO, capture_output=True, text=True).stdout.strip()
    if not (day := ask("log", "-1", "--format=%cs")) or ask("status", "--porcelain"):
        return "not committed yet"
    return (lambda d: f"{d.day} {d:%B %Y}")(date.fromisoformat(day))


def begin(name, what):
    page, line = Page(), line_of(name)
    y = page.text(EDGE, 9, name[0].upper() + name[1:], 19, weight="bold")
    page.text(PAGE[0] - EDGE, 10.5, what, 11, colour=GREY, across="right")
    if line["what it is"].lower() != name:
        y = page.text(EDGE, y, line["what it is"], 10, PAGE[0] - 2 * EDGE)
    return page, line, y


def finish(page, name, words):
    page.text(EDGE, PAGE[1] - 9.5, f"{words} The part as drawn on {drawn_on(name)}.", 7, PAGE[0] - 2 * EDGE, GREY)
    SHEETS.mkdir(parents=True, exist_ok=True)
    for kind in ("pdf", "png"):
        page.figure.savefig(SHEETS / f"{cam.slug(name)}.{kind}", dpi=200)
    plt.close(page.figure)
    print(f"{name}: {(SHEETS / cam.slug(name)).relative_to(solids.REPO)}.pdf")


# ---------------------------------------------------------------- milled

def pieces(line):
    """How many are made: those on the arm, or for what stands beside it what is to buy."""
    return line["on the arm"] if line["on the arm"] != "0" else line["to buy"]


def count(n, what):
    return f"{NUMBER[n - 1]} {what}{'s' * (n > 1)}"


def for_the_drawing(name):
    """The part's row in docs/making.md, "For the shop drawings": what is cut last, and what else counts."""
    text = (solids.REPO / "docs" / "making.md").read_text(encoding="utf-8").split("## For the shop drawings")[1].split("\n## ")[0]
    rows = [[re.sub(r"\[([^\]]*)\]\([^)]*\)|[*`]", r"\1", cell).strip() for cell in row.strip(" |").split("|")] for row in text.splitlines() if row.startswith("|")]
    return next(r[1:] for r in rows if cam.slug(r[0].lower().replace("tool holder, ", "holder ")) == cam.slug(name))


def in_words(c, minutes):
    """A clamping's steps as rows: what, with which tool, minutes. All centre drilling is one row."""
    rows = []
    for step, took in zip(c["steps"], minutes):
        kind, _, size = step["tool"].rpartition(" ")
        tool = {"mill": "end mill", "spot": "centre drill", "bevel": "bevel cutter", "ream": "reamer"}.get(kind, kind) + f" {size}"
        if " out " in step["tool"]:                                         # it stands further out of its chuck than the shop's table says
            tool = "mill {}, {} out".format(*re.findall(r"\d+", step["tool"]))
        what, n = SAYS.get(step["strategy"]), len(step.get("faces", []))
        if what is None:
            what = {"centre": "centre", "drill": "drill", "sink": "sink", "floor": "floor of", "bore": "bore", "ream": "ream", "tap": "tap"}.get(step["name"].split()[0], step["name"])
            what += f" {n} hole{'s' * (n > 1)}"
        if step["name"].startswith("centre") and rows and rows[-1][1] == tool:
            n += int(rows[-1][0].split()[1])
            rows[-1] = [f"centre {n} holes", tool, rows[-1][2] + took]
        else:
            rows.append([what, tool, took])
    return rows


views = lru_cache(1)(cam.views)


def finished(shape, job):
    """The finished part, an arrow for each side a tool comes from."""
    draw, (lo, hi) = cam.scene_tools(), size_of(shape)
    part, edges = draw.mesh(mill.triangles(shape))
    first = job["clampings"][0]
    up, right, middle, marks = cam.unit(first["up"]), cam.unit(first["right"]), (lo + hi) / 2, []
    actors, big = [draw.actor(part, (.84, .85, .87)), draw.lines(edges)], np.linalg.norm(hi - lo) / 130
    for side in dict.fromkeys(c["up"] for c in job["clampings"]):
        way = cam.unit(side)
        aside = 0 if abs(way @ up) < .9 else .5 * abs((hi - lo) @ right) + 46 * big         # beside the part, so that it hides nothing
        behind = way @ (.45 * right + .80 * np.cross(right, up)) < 0
        over = .5 * abs((hi - lo) @ up) + 8 * big if behind and not aside else 0             # what comes from behind the picture goes over the part
        tip = middle + aside * right + over * up + way * (abs((hi - lo) @ way) / 2 * (1 if not aside else .3) + 3 * big)
        actors.append(draw.actor(draw.rod(tip + 24 * big * way, tip, 3.0 * big, 8.0 * big), (.72, .33, .10)))
        marks.append((" and ".join(str(i) for i, c in enumerate(job["clampings"], 1) if c["up"] == side), tip + 31 * big * way))
    image, places, _ = draw.shot(actors, up, right, middle, lean=(.45, .80, .62), marks=[at for _, at in marks])
    image, places = cropped(image, places, 30)
    return image, [(words, p) for (words, _), p in zip(marks, places)]


def milled(name, tall=82.0):
    """`tall`: mm, the most a clamping's picture takes; less where the page would be too long."""
    job, pictures = views(name)
    shape, folder = solids.step(cam.step_file(name)), cam.OUT / cam.slug(name)
    result, times = (json.loads((folder / f).read_text(encoding="utf-8")) for f in ("result.json", "times.json"))
    if result["bad"]:
        raise cam.NotNow("failed", f"its simulated cut has {len(result['bad'])} faults (python CAD/cam.py check)")
    last, more = for_the_drawing(name)
    metal, block, (lo, hi) = job.get("metal", "6061"), np.array(job["block"]), size_of(shape)
    page, line, y = begin(name, "making sheet, milled")
    y = page.text(EDGE, y + .5, "A recommendation, tried in a simulated cut. How it is cut is the shop's choice. Sizes and tolerances: on the drawing.", 8.5, PAGE[0] - 2 * EDGE, GREY) + 3
    image, places = finished(shape, job)
    to = page.picture(image, EDGE, y, 84, 70)
    for words, p in places:
        page.axes.text(*to(p), words, fontsize=11, fontweight="bold", color="#a8501a", ha="center", va="center")
    n = len(job["clampings"])
    grams = solids.volume(shape) / 1000 * DENSITY[metal]
    kept = []                                                               # faces that are the block's own
    for side, (k, s) in mill.AXES.items():
        if abs((hi if s > 0 else lo)[k] - block[1 if s > 0 else 0][k]) < .01:
            over, under = (next((c["side"].split(",")[0] for c in job["clampings"] if mill.AXES[c["up"]] == (k, way)), None) for way in (s, -s))
            kept.append(over or (f"the side opposite {under}" if under else "one of its sides"))
    used = sorted({(kind, float(size.split(" ")[0].strip("M"))) for t in job["tools"] for kind, size in [t.split(" ", 1) if not t.startswith("flat") else ("drill", t.split()[-1])]})
    names = dict(mill="end mills", drill="drills", ream="reamer", tap="taps", spot="centre drill", bevel="bevel cutter")
    tools = "; ".join(f"{names[k]} {', '.join(f"{'M' * (k == 'tap')}{d:g}" for kind, d in sorted(used, reverse=True) if kind == k)}" for k in names if any(kind == k for kind, _ in used))
    rows = [("Place", line["where it goes"]), ("Pieces", pieces(line)), ("Material", re.sub(r"^CNC( from [^,]*)?, ", "", line["how"])), ("Block", f"{by(block[1] - block[0])}, {weighs(np.prod(block[1] - block[0]) / 1000 * DENSITY[metal])}"),
            ("Finished", f"{by(hi - lo)}, {weighs(grams)}"), ("Process", f"3-axis mill, {count(sum(not c['stays'] for c in job['clampings']), 'clamping')}{', held in two ways one after the other' * any(c['stays'] for c in job['clampings'])}. The arrows show where the tool comes from"),
            ("Cutting", f"about {result['minutes']:.0f} minutes, tool changes counted, clamping not"), ("Tools", tools),
            ("As supplied", "no face: all are cut" if not kept else kept[0] if len(kept) == 1 else "both faces")]
    if name in machining.REASONS:
        rows.append((f"Why {NUMBER[n - 1]}", sentence(machining.REASONS[name])))
    below = page.pairs(EDGE + 90, y + 1, rows, PAGE[0] - 2 * EDGE - 90, 23)
    y = max(y + 72, below + 2)
    # the clampings side by side
    gap = 5.0
    wide = (PAGE[0] - 2 * EDGE - (n - 1) * gap) / n
    high = min(tall, wide * pictures[0].shape[0] / pictures[0].shape[1])
    y = page.key(EDGE, y, [(tone(cam.FRESH), "cut in this clamping"), (tone(cam.THERE), "the part from before"), (tone(cam.STOCK), "still to be cut away"), ((.55, .66, .86), "jaws, screws"), ((.62, .63, .66), "what it lies on")] + [((.86, .78, .64), "board")] * any(c["board"] for c in job["clampings"])) + 1
    tops, ends = [], []
    for k, c in enumerate(job["clampings"]):
        tops.append(page.title(EDGE + k * (wide + gap), y, f"{k + 1}. Tool over {c['side'] if n < 3 else c['side'].split(',')[0]}", wide))
    y = max(tops) + .5
    for k, (c, image) in enumerate(zip(job["clampings"], pictures)):
        x = EDGE + k * (wide + gap)
        page.picture(image, x, y, wide, high)
        at = page.text(x, y + high + 2, "Held: " + c["held"] + ".", 8.5, wide) + 2
        rows = in_words(c, [times["steps"][f"{k + 1}-{i}"]["seconds"] for i in range(1, len(c["steps"]) + 1)])
        small = 8.0 if n < 3 and len(rows) < 13 else 7.2 if n < 4 else 6.4
        for what, tool, took in rows:
            page.text(x, at, what, small)
            page.text(x + wide * (.52 if n < 3 else .47), at, tool, small, colour=GREY)
            at = page.text(x + wide, at, f"{max(took / 60, .1):.1f}{' min' * (n < 3)}", small, colour=GREY, across="right") + .5
        ends.append(at)
    y = max(ends) + 3
    y = page.title(EDGE, y, "Cut last, and what it has to be true to", PAGE[0] - 2 * EDGE)
    y = page.text(EDGE, y, sentence(last), 8.5, PAGE[0] - 2 * EDGE) + 2.5
    y = page.title(EDGE, y, "What else the shop should know", PAGE[0] - 2 * EDGE)
    y = page.text(EDGE, y, sentence(more), 8.5, PAGE[0] - 2 * EDGE)
    if (over := y - PAGE[1] + 11) > 0:
        plt.close(page.figure)
        if high - over < 30:
            raise ValueError(f"{name}: the page is {over:.0f} mm too long")
        return milled(name, high - over)
    finish(page, name, "Written by script from the drawn part and its simulated cut.")


# ---------------------------------------------------------------- printed

def finer(tri, most):
    """The same skin in triangles whose sides are no longer than this."""
    done = []
    while len(tri):
        sides = np.linalg.norm(tri - np.roll(tri, -1, 1), axis=2)
        long = sides.max(1) > most
        done.append(tri[~long])
        t, k = tri[long], sides[long].argmax(1)
        i = np.arange(len(t))
        a, b, c = t[i, k], t[i, (k + 1) % 3], t[i, (k + 2) % 3]
        tri = np.concatenate([np.stack([a, (a + b) / 2, c], 1), np.stack([(a + b) / 2, b, c], 1)])
    return np.concatenate(done)


def hanging(tri, up, steepest, layer):
    """What hangs flatter than the printer can do without support: patches of triangles, each with its area, how wide it is at its narrowest, and which of its triangles
    see the bed below them."""
    cross = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    area = np.linalg.norm(cross, axis=1) / 2
    down, floor = -(cross @ up) / np.maximum(2 * area, 1e-12), (tri @ up).min()
    k = np.flatnonzero((down > np.cos(np.radians(steepest)) + 1e-3) & ((tri @ up).max(1) > floor + layer + 1e-3) & (area > 1e-6))
    if not len(k):
        return []
    corners, which = np.unique(tri[k].reshape(-1, 3).round(3), axis=0, return_inverse=True)
    which = which.reshape(-1, 3)
    links = coo_matrix((np.ones(3 * len(k)), (np.repeat(np.arange(len(k)), 3), len(k) + which.ravel())), shape=(len(k) + len(corners),) * 2)
    patch = connected_components(links, directed=False)[1][:len(k)]
    side = np.roll(np.abs(up), 1)
    flat, out = np.array([side, np.cross(up, side)]), []
    for g in np.unique(patch):
        mine = k[patch == g]
        p = tri[mine].reshape(-1, 3) @ flat.T
        narrow = min(np.ptp(p @ [np.cos(a), np.sin(a)]) for a in np.radians(range(0, 180, 3)))
        out.append(dict(tri=mine, area=float(area[mine].sum()), narrow=float(narrow)))
    return out


def printed(name):
    lies = tomllib.loads((solids.CAD / "printing.toml").read_text(encoding="utf-8"))
    printer, up = lies["printer"], cam.unit(lies[cam.slug(name)]["up"])
    checked = cam.OUT / cam.slug(name) / "print.json"
    if not checked.exists():
        raise cam.NotNow("not checked yet", "the checker has not seen it: only Fusion runs it (docs/making.md)")
    checked = json.loads(checked.read_text(encoding="utf-8"))
    if checked["print"] != hashlib.md5(cam.step_file(name).read_bytes()).hexdigest() or checked["up"] != lies[cam.slug(name)]["up"]:
        raise cam.NotNow("out of date", "it has changed since the checker saw it")
    shape = solids.step(cam.step_file(name))
    tri, probe, draw = mill.triangles(shape), solids.Probe(shape), cam.scene_tools()
    lo, hi = tri.reshape(-1, 3).min(0), tri.reshape(-1, 3).max(0)
    edges, tri = draw.lines(draw.mesh(tri)[1]), finer(tri, 1.5)
    floor, high = min(lo @ up, hi @ up), abs((hi - lo) @ up)
    page, line, y = begin(name, "making sheet, printed")
    y = page.text(EDGE, y + .5, "How it lies on the bed, what hangs, and what the checker of the owner's rules for printed parts says.", 8.5, PAGE[0] - 2 * EDGE, GREY) + 3
    # what hangs: over the bed it gets support, over the part itself none
    bed, gaps, posts, warm = 0.0, [], [], np.zeros(len(tri), int)
    for patch in hanging(tri, up, printer["steepest"], printer["layer"]):
        t = tri[patch["tri"]]
        area = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) / 2
        sees = np.array([probe.free(q.mean(0) - .05 * up, -up) for q in t])
        bed += area[sees].sum()
        warm[patch["tri"]] = np.where(sees, 1, 2)
        posts += list(t[sees])
        if (~sees).any() and area[~sees].sum() > 1:
            gaps.append((float(area[~sees].sum()), patch["narrow"]))
    first = np.roll(np.abs(up), 1)
    right = first if abs((hi - lo) @ first) >= abs((hi - lo) @ np.cross(up, first)) else np.cross(up, first)
    middle, colours = (lo + hi) / 2, {0: (.84, .85, .87), 1: (.95, .57, .24), 2: (.98, .82, .35)}
    actors = [draw.actor(draw.mesh(tri[warm == k])[0], colours[k]) for k in colours if (warm == k).any()] + [edges]
    plate = [np.minimum(lo, hi) - 12, np.maximum(lo, hi) + 12]
    axis = int(np.argmax(np.abs(up)))
    plate[0][axis], plate[1][axis] = sorted((floor * up[axis], (floor - 2) * up[axis]))
    rim = {}                                                                 # the support, down to the bed: only its outside
    for t in posts:
        for i in range(3):
            rim.setdefault(tuple(sorted((tuple(t[i].round(3)), tuple(t[i - 1].round(3))))), []).append((t[i], t[i - 1]))
    below = lambda p: p - ((p @ up) - floor) * up
    under = [np.array(q) for sides in rim.values() if len(sides) == 1 for a, b in sides for q in ((a, b, below(a)), (b, below(b), below(a)))]
    grid = []
    for k in [j for j in range(3) if j != axis]:
        for v in np.arange(np.ceil(plate[0][k] / 10) * 10, plate[1][k], 10):
            a, b = plate[0].copy(), plate[1].copy()
            a[k] = b[k] = v
            a[axis] = b[axis] = (floor + .05) * up[axis]
            grid.append(draw.actor(draw.rod(a, b, .25), (.60, .63, .68)))
    scene = actors + [draw.actor(draw.box(*plate), (.90, .92, .94))] + grid + ([draw.actor(draw.mesh(np.array(under))[0], (.95, .57, .24), .25)] if under else [])
    above = cropped(draw.shot(scene, up, right, middle, lean=(.5, .8, .6))[0])[0]
    below = cropped(draw.shot(actors, up, right, middle, lean=(.5, .8, -.75))[0])[0]
    tall = min(100.0, 120 * above.shape[0] / above.shape[1])
    page.picture(above, EDGE, y, 120, tall)
    page.picture(below, EDGE + 124, y, PAGE[0] - 2 * EDGE - 124, tall)
    page.text(EDGE, y + tall + 1, "On the bed, as it is printed. One square is 10 mm", 8, colour=GREY)
    page.text(EDGE + 124, y + tall + 1, "The same seen from below", 8, colour=GREY)
    y = page.key(EDGE, y + tall + 7, [(colours[1], "hangs over the bed: gets support"), (colours[2], "hangs over the part itself: the printer bridges it")]) + 3
    half = (PAGE[0] - 2 * EDGE - 8) / 2
    top = y
    y = page.title(EDGE, top, "The print", half)
    base = [t for t in tri if ((t @ up) < floor + 1e-3).all()]
    foot = sum(np.linalg.norm(np.cross(t[1] - t[0], t[2] - t[0])) / 2 for t in base)
    rows = [("Place", line["where it goes"]), ("Pieces", line["on the arm"]), ("Material", line["how"].split(", ")[-1]), ("Size", by(hi - lo)), ("Height", f"{high:.4g} mm, {round(high / printer['layer'])} layers of {printer['layer']} mm"),
            ("On the bed", f"{foot / 100:.1f} cm²"), ("Weighs", f"about {weighs(solids.volume(shape) / 1000 * ABS * FILL)}, without support"),
            ("Profile", f"{printer['walls']} walls, {printer['top_and_bottom']} layers above and below, {printer['infill']}")]
    left = page.pairs(EDGE, y, rows, half, 21)
    x = EDGE + half + 8
    y = page.title(x, top, "How it lies, and what needs support", half)
    y = page.text(x, y, sentence(line["note"]), 8.5, half) + 1.5
    words = f"Measured: {bed / 100:.1f} cm² hang over the bed, flatter than {printer['steepest']} degrees, and get support from it." if bed > 1 else "Measured: nothing hangs over the bed, so it needs no support."
    y = page.text(x, y, words, 8.5, half) + 1.5
    if gaps:
        widest = max(g for _, g in gaps)
        y = page.text(x, y, f"{sum(a for a, _ in gaps) / 100:.1f} cm² hang over the part itself, in {len(gaps)} place{'s' * (len(gaps) > 1)}, the widest {widest:.0f} mm across: "
                      + ("the printer bridges that." if widest <= SHORT else f"more than the {SHORT:.0f} mm it bridges well."), 8.5, half, DARK if widest <= SHORT else RED)
    y = max(y, left) + 3
    y = page.title(EDGE, y, "What the checker says", PAGE[0] - 2 * EDGE)
    verdict = next(s.split()[1] for s in checked["said"] if s.strip().startswith("VERDICT"))
    y = page.text(EDGE, y, {"FAIL": "Fails: it would not come out as drawn.", "WARN": "Prints. Look at these on purpose:", "PASS": "Passes."}[verdict], 10, colour=GREEN if verdict == "PASS" else RED if verdict == "FAIL" else DARK, weight="bold") + 1
    for said in checked["said"]:
        kind, _, words = said.strip().partition(" ")
        if kind in ("FAIL", "WARN"):
            page.text(EDGE, y, {"FAIL": "fault", "WARN": "look at"}[kind], 8.5, colour=RED if kind == "FAIL" else GREY, weight="bold")
            words = re.sub(r"\(([\d.]+(?:, [\d.]+)+)\)", lambda m: m[1].replace(", ", " / "), words)          # its lists, readable
            y = page.text(EDGE + 16, y, sentence(re.sub(r" -- (\w)", lambda m: ". " + m[1].upper(), re.sub(r"[\[\]]", "", words))), 8.5, PAGE[0] - 2 * EDGE - 16) + .9
    finish(page, name, "Written by script from the drawn part.")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    cut = {p["name"] for p in tomllib.loads((solids.CAD / "clampings.toml").read_text(encoding="utf-8")).values()}
    prints = {p["name"] for p in tomllib.loads((solids.CAD / "printing.toml").read_text(encoding="utf-8")).values() if "name" in p}
    bad = 0
    for name in sys.argv[1:] or sorted(cut) + sorted(prints):
        try:
            if name not in cut | prints:
                raise cam.NotNow("unknown", "neither CAD/clampings.toml nor CAD/printing.toml has it")
            (milled if name in cut else printed)(name)
        except cam.NotNow as e:
            bad += 1
            for kind in ("pdf", "png"):
                (SHEETS / f"{cam.slug(name)}.{kind}").unlink(missing_ok=True)
            print(f"{name}: no sheet, {e}")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
