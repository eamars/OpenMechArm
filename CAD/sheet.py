"""A making sheet for each made part: one page that says how it is best made, with pictures of the part as it is drawn.

  python CAD/sheet.py                         every part. It takes some ten minutes
  python CAD/sheet.py "forearm end wall"      one part: its page docs/making-sheets/forearm-end-wall.md with its pictures, and the first page there, README.md;
                                              the same on one sheet for the shop in out/making/sheets, as .pdf and .png
  python CAD/sheet.py current                 which pages are older than their part, and which made part has none and no reason for it. Some seconds

Milled: from what block, how it is held in each clamping, with which tools, what is cut last and what that has to be true to. From CAD/clampings.toml, the simulated
cut (CAD/cam.py check) and docs/making.md, "For the shop drawings".
Printed: how it lies on the bed (CAD/printing.toml), what hangs and needs support, measured here; the material and the note from BOM.csv; the verdict of the checker of the
owner's skill design-for-3dp, which runs in Fusion (CAD/cam_fusion.py, "print").

Turned, the sawn strip and the lock's small pads: from what stock, how it is held and what is cut then (CAD/turning.toml), and its sizes, measured on a cut through it.

Nothing is typed here. A part whose simulated cut or whose check in Fusion is not of the part as drawn now gets no sheet, and its old one in out/ is taken away. Its page
in docs stays, and `current` calls it older than its part: the simulated cuts are not in git, so that a fresh copy of the repository could not write it again.
"""

from __future__ import annotations

import hashlib
import io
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
DOCS = solids.REPO / "docs" / "making-sheets"
MADE = DOCS / "made.json"                               # of each page: the part, its row on the first page, and what it was made from
DENSITY = {"6061": 2.70, "7075": 2.81, "steel": 7.85, "POM": 1.41}    # g/cm3
ABS, FILL = 1.05, .8                                    # g/cm3, and what is left of a solid print at the owner's walls and infill (assumed)
NUMBER = ["one", "two", "three", "four"]
SHORT = 20.0                                            # mm, the widest gap a print bridges without a closer look (the checker's own limit)
LONG = 16                                               # rows of steps in one clamping: a longer list is drawn together
FREE = 5.0                                              # mm²: what hangs free in one place and is smaller only curls a little (assumed)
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
        self.cuts, self.said, self.row = {}, [], ""         # for the page in docs: its pictures, as places on this one; its words; its row on the first page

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

    def cut(self, what, x, y, wide, high, shown=None):
        """This place of the page is a picture of the page in docs. Returns it as it stands there, `shown` pixels wide."""
        self.cuts[what] = (x, y, wide, high)
        return f'<img src="{{slug}}-{what}.png" alt="{what.replace("-", " ")}"{f' width="{shown}"' if shown else ""}>'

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
    return f"{grams / 1000:.2f} kg" if grams >= 100 else f"{grams:.0f} g" if grams >= 1 else f"{grams:.1f} g"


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


def called_(name, line):
    """Its name on its page: a piece of the skin has the one of the parts list."""
    return line["what it is"] if name.startswith("skin, ") else name


def begin(name, what, called=None):
    page, line = Page(), line_of(name)
    called = called or called_(name, line)
    y = page.text(EDGE, 9, called[0].upper() + called[1:], 19, weight="bold")
    page.text(PAGE[0] - EDGE, 10.5, what, 11, colour=GREY, across="right")
    page.said = [f"# {called[0].upper() + called[1:]}", f"{what[0].upper() + what[1:]}. [All sheets](README.md) · [the part as a STEP file](../../{cam.step_file(name).relative_to(solids.REPO).as_posix()})"]
    if line["what it is"].lower() not in (name, called.lower()):
        y = page.text(EDGE, y, line["what it is"], 10, PAGE[0] - 2 * EDGE)
        page.said.append(f"**{sentence(line['what it is'])}**")
    return page, line, y


def finish(page, name, words):
    page.text(EDGE, PAGE[1] - 9.5, f"{words} The part as drawn on {drawn_on(name)}.", 7, PAGE[0] - 2 * EDGE, GREY)
    SHEETS.mkdir(parents=True, exist_ok=True)
    for kind in ("pdf", "png"):
        page.figure.savefig(SHEETS / f"{cam.slug(name)}.{kind}", dpi=200)
    publish(page, name, f"{words} The part as drawn on {drawn_on(name)}.")
    plt.close(page.figure)
    print(f"{name}: {(SHEETS / cam.slug(name)).relative_to(solids.REPO)}.pdf")


# ---------------------------------------------------------------- the pages in docs

def cell(words):
    return words.replace("|", "\\|").replace("\n", " ")


def facts(rows):
    return "\n".join(["| | |", "| --- | --- |", *(f"| {name} | {cell(words)} |" for name, words, *_ in rows)])


def beside(titles, *rows):
    """A table with a column for each title."""
    line = lambda cells: "| " + " | ".join(cell(c) for c in cells) + " |"
    return "\n".join([line(titles), line(["---"] * len(titles)), *map(line, rows)])


def alike(titles, *rows):
    """The same with columns of one width, whatever stands in them: so their pictures come out equally large."""
    row = lambda tag, cells: "<tr>" + "".join(f'<{tag} width="{100 // len(titles)}%" valign="top">{c}</{tag}>' for c in cells) + "</tr>"
    return "\n".join(["<table>", row("th", titles), *(row("td", r) for r in rows), "</table>"])


def made():
    return json.loads(MADE.read_text(encoding="utf-8")) if MADE.is_file() else {}


@lru_cache
def described():
    """{part: (how it is made, what its file in CAD says of it)}"""
    out = {}
    for kind in ("clampings", "turning", "printing"):
        text = tomllib.loads((solids.CAD / f"{kind}.toml").read_text(encoding="utf-8"))
        out |= {p["name"]: (kind, [p, text.get("printer")]) for p in text.values() if "name" in p}
    return out


def source(name):
    """What a part's page is made from, as far as git has it."""
    kind, how = described()[name]
    line = line_of(name)
    said = [how, [line[k] for k in ("what it is", "where it goes", "how", "note")], pieces(line)]
    if kind == "clampings":
        said += [machining.REASONS.get(name), for_the_drawing(name)]
    return hashlib.md5(cam.step_file(name).read_bytes() + json.dumps(said, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def publish(page, name, foot):
    """The page in docs: the words as text, the pictures cut out of the sheet."""
    from PIL import Image
    DOCS.mkdir(parents=True, exist_ok=True)
    slug, shot, k = cam.slug(name), io.BytesIO(), 300 / 25.4
    page.figure.savefig(shot, format="png", dpi=300)
    whole = Image.open(shot).convert("RGB")
    for what, (x, y, wide, high) in page.cuts.items():
        image = np.asarray(whole.crop([round(k * v) for v in (max(x, 0), y, x + wide, y + high)]))
        Image.fromarray(cropped(image)[0]).quantize(128, dither=Image.Dither.NONE).save(DOCS / f"{slug}-{what}.png", optimize=True)
    (DOCS / f"{slug}.md").write_text("\n\n".join([*page.said, f"<sub>{foot}</sub>"]).replace("{slug}", slug) + "\n", encoding="utf-8", newline="\n")
    row = [q.replace("{slug}", slug) for q in page.row]
    MADE.write_text(json.dumps(dict(sorted((made() | {slug: dict(name=name, row=row, of=source(name))}).items())), indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def tidy():
    """Takes away the pages of parts that are not made any more, and the pictures that no page names."""
    pages = {slug: p for slug, p in made().items() if p["name"] in described()}
    if pages != made():
        MADE.write_text(json.dumps(pages, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    for f in DOCS.glob("*.md"):
        if f.stem not in pages and f.name != "README.md":
            f.unlink()
    every = "".join(f.read_text(encoding="utf-8") for f in DOCS.glob("*.md") if f.name != "README.md")
    for f in DOCS.glob("*.png"):
        if f'"{f.name}"' not in every:
            f.unlink()


SKIN = "their pages are still to be made"


def without():
    """[(part, why it has no page)]: every made part on the parts list that nobody has told how to make, or whose page could not be written yet."""
    pages, files, out = made(), {str(cam.step_file(n).relative_to(solids.CAD)).replace("\\", "/"): n for n in described()}, []
    for line in bom.lines():
        if not line["sku"].startswith(("MET-", "PRT-")) or line["how"] == "buy":
            continue
        its = [files[f] for f in bom.drawn_as(line) if f in files]
        if its and cam.slug(its[0]) in pages:
            continue
        skin = any(f.startswith("skin/") for f in bom.drawn_as(line))
        out.append((line["what it is"], SKIN if skin else "it has changed since its last check, and the check is still to be run" if its else
                    "not for the first arm" if line["state"] == "later" else "only an outline so far" if line["state"] == "only an outline" else None))
    return out


PRINTED = """**How a printed part is weighed between easy to print and strong.** A judgement, in this order, and not a law:

1. **Strength first.** The layers run along the main load: across them a part bears half as much, 5 MPa against 10.
2. **What has to be true never lies on support:** teeth, seats, a face on which a joint, a rail or a sensor lies. It lies on the bed, stands upright or is printed last, on top.
3. **Few parts and few screws.** No part is cut in two or made weaker only to save support.
4. **Support of HIPS is fine** where it grows from the bed and a hand gets it out.
5. **A part that lies well and is weak in one place** gets a little more plastic there, before the whole part is turned.

The gripper's jaw shows it. It is one piece and stands on its lug, teeth up, all the rest on HIPS. So finger and plate bend along the layers, and the faces on the carriage and on what is gripped stand upright. Only the rack's teeth bend across the layers: 3.6 MPa at 50 N. What lies on support touches nothing: the rack's back, the plate's outer side and one side of the finger."""


def first_page():
    """README.md of the pages: every made part, in the order of the files that say how."""
    pages = made()
    groups = {"clampings": [], "turning": [], "printing": [], "skin": []}
    for name in described():
        if row := pages.get(cam.slug(name), {}).get("row"):
            groups["skin" if name.startswith("skin, ") else described()[name][0]].append(row)
    head = {"clampings": ("Milled", ["", "Part", "Where it goes", "Block", "Clampings", "Cutting"]), "turning": ("Turned, sawn, and the lock's pads", ["", "Part", "Where it goes", "Cut from", "Clampings"]),
            "printing": ("Printed", ["", "Part", "Where it goes", "Height", "Support", "The checker"]), "skin": ("The printed skin", ["", "Piece", "Where it goes", "Height", "Support", "The checker"])}
    out = ["# How each part is made", "One page for each part we have made or print ourselves: from what it is cut, how it is held in each clamping, with which tools, and what is cut last; or how it lies on the "
           "printer's bed and what needs support. Each is a recommendation: how a part is cut stays the shop's business. What the milled parts have in common and what they taught is in [Making the milled parts](../making.md).",
           "The pages are written by [`CAD/sheet.py`](../../CAD/sheet.py) from the drawn parts, so nothing is changed here by hand. `python CAD/sheet.py current` tells which page is older than its part."]
    for kind, rows in groups.items():
        title, names = head[kind]
        out += [f"## {title}"] + ["Still being worked on, so a piece may change: each page is of the piece as drawn on the day it names."] * (kind == "skin") + [PRINTED] * (kind == "printing") + [beside(names, *rows)] if rows else []
    if left := without():
        reasons = {}
        for part, why in left:
            reasons.setdefault(why or "nobody has said why", []).append(part)
        out += ["## Without a page so far", "\n".join(f"- **{'; '.join(parts) if why != SKIN else f'{len(parts)} pieces of the printed skin'}:** {why}." for why, parts in reasons.items())]
    (DOCS / "README.md").write_text("\n\n".join(out) + "\n", encoding="utf-8", newline="\n")


def behind():
    """Which pages do not belong to the parts as they are drawn now, in words; nothing if all do."""
    pages, known, out = made(), {cam.slug(n): n for n in described()}, []
    old = [p["name"] for slug, p in pages.items() if slug in known and p["of"] != source(known[slug])]
    out += [f"{', '.join(old)}: older than the part, python CAD/sheet.py"] * bool(old)
    out += [f"{p['name']}: a page of a part that is not made any more" for slug, p in pages.items() if slug not in known]
    out += [f"{part}: no page, and no reason for it" for part, why in without() if why is None]
    text = {f: f.read_text(encoding="utf-8") for f in DOCS.glob("*.md")}
    named = {q for t in text.values() for q in re.findall(r'(?:src="|\]\()([\w-]+\.(?:png|md))', t)}
    there = {f.name for f in DOCS.iterdir()} - {"README.md", MADE.name} if DOCS.is_dir() else set()
    return out + [f"{f}: named on a page, and not there" for f in sorted(named - there - {"README.md"})] + [f"{f}: there, and on no page" for f in sorted(there - named)]


# ---------------------------------------------------------------- milled

def pieces(line):
    """How many are made: those on the arm, or for what stands beside it what is to buy."""
    return next((n for n in (line["on the arm"], line["to buy"]) if n != "0"), "none yet: " + line["state"])


def count(n, what):
    return f"{NUMBER[n - 1]} {what}{'s' * (n > 1)}"


def numbered(clampings):
    """Each clamping's number. Where only what holds the part changes, its place stays: both have one number, 1a and 1b."""
    of, out = [sum(not c["stays"] for c in clampings[:k + 1]) for k in range(len(clampings))], []
    for k, n in enumerate(of):
        out.append(f"{n}{'abc'[of[:k].count(n)] if of.count(n) > 1 else ''}")
    return out


def for_the_drawing(name):
    """The part's row in docs/making.md, "For the shop drawings": what is cut last, and what else counts."""
    text = (solids.REPO / "docs" / "making.md").read_text(encoding="utf-8").split("## For the shop drawings")[1].split("\n## ")[0]
    rows = [[re.sub(r"\[([^\]]*)\]\([^)]*\)|[*`]", r"\1", cell).strip() for cell in row.strip(" |").split("|")] for row in text.splitlines() if row.startswith("|")]
    return next(r[1:] for r in rows if cam.slug(r[0].lower().replace("tool holder, ", "holder ")) == cam.slug(name))


def in_words(c, minutes):
    """A clamping's steps as rows: what, with which tool, minutes. All centre drilling is one row, and so is the same work with the same tool in several steps."""
    rows = []
    for step, took in zip(c["steps"], minutes):
        kind, _, size = step["tool"].rpartition(" ")
        tool = {"mill": "end mill", "spot": "centre drill", "bevel": "bevel cutter"}.get(kind, kind) + f" {size}"
        if " out " in step["tool"]:                                         # it stands further out of its chuck than the shop's table says
            tool = "mill {}, {} out".format(*re.findall(r"\d+", step["tool"]))
        what, n = SAYS.get(step["strategy"]), len(step.get("faces", []))
        if what is None:
            what = {"centre": "centre", "drill": "drill", "sink": "sink", "floor": "floor of", "bore": "bore", "tap": "tap"}.get(step["name"].split()[0], step["name"])
            what += f" {n} hole{'s' * (n > 1)}"
        if step["name"].startswith("centre") and rows and rows[-1][1] == tool:
            n += int(rows[-1][0].split()[1])
            rows[-1] = [f"centre {n} holes", tool, rows[-1][2] + took]
        elif rows and rows[-1][:2] == [what, tool]:
            rows[-1][2] += took
        else:
            rows.append([what, tool, took])
    if len(rows) > LONG:                                                    # the same work with one tool after the other is one row
        short = []
        for what, tool, took in rows:
            kind, size = tool.rsplit(" ", 1)
            if short and re.sub(r"\d+ holes?", "", short[-1][0]) == re.sub(r"\d+ holes?", "", what) and short[-1][1].startswith(kind + " "):
                n = [int(re.search(r"\d+", w)[0]) for w in (short[-1][0], what) if re.search(r"\d+", w)]
                short[-1] = [re.sub(r"\d+ holes?", f"{sum(n)} holes", what), short[-1][1] if size in short[-1][1][len(kind):].replace(",", "").split() else f"{short[-1][1]}, {size}", short[-1][2] + took]
            else:
                short.append([what, tool, took])
        return short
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
        marks.append((" and ".join(dict.fromkeys(i.rstrip("abc") for i, c in zip(numbered(job["clampings"]), job["clampings"]) if c["up"] == side)), tip + 31 * big * way))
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
    of_part = page.cut("part", EDGE - 4, y - .5, 92, 71.5, 520)
    n, moved = len(job["clampings"]), sum(not c["stays"] for c in job["clampings"])
    grams = solids.volume(shape) / 1000 * DENSITY[metal]
    kept = []                                                               # faces that are the block's own
    for side, (k, s) in mill.AXES.items():
        if abs((hi if s > 0 else lo)[k] - block[1 if s > 0 else 0][k]) < .01:
            over, under = (next((c["side"].split(",")[0] for c in job["clampings"] if mill.AXES[c["up"]] == (k, way)), None) for way in (s, -s))
            kept.append(over or (f"the side opposite {under}" if under else "one of its sides"))
    used = sorted({(kind, float(size.split(" ")[0].strip("M"))) for t in job["tools"] for kind, size in [t.split(" ", 1) if not t.startswith("flat") else ("drill", t.split()[-1])]})
    many = {kind for kind, _ in used if sum(k == kind for k, _ in used) > 1}
    names = {k: name + "s" * (k in many) for k, name in dict(mill="end mill", drill="drill", tap="tap", spot="centre drill", bevel="bevel cutter").items()}
    tools = "; ".join(f"{names[k]} {', '.join(f"{'M' * (k == 'tap')}{d:g}" for kind, d in sorted(used, reverse=True) if kind == k)}" for k in names if any(kind == k for kind, _ in used))
    rows = [("Place", line["where it goes"]), ("Pieces", pieces(line)), ("Material", re.sub(r"^CNC( from [^,]*)?, ", "", line["how"])), ("Block", f"{by(block[1] - block[0])}, {weighs(np.prod(block[1] - block[0]) / 1000 * DENSITY[metal])}"),
            ("Finished", f"{by(hi - lo)}, {weighs(grams)}"), ("Process", f"3-axis mill, {count(moved, 'clamping')}{''.join(f", {'number ' + i[:-1] if moved > 1 else 'the part'} held in two ways one after the other" for i in numbered(job['clampings']) if i.endswith('b'))}. {'The arrows show' if moved > 1 else 'The arrow shows'} where the tool comes from"),
            ("Cutting", f"about {result['minutes']:.0f} minutes, tool changes counted, clamping not"), ("Tools", tools),
            ("As supplied", "no face: all are cut" if not kept else kept[0] if len(kept) == 1 else "both faces")]
    if name in machining.REASONS:
        rows.append((f"Why {NUMBER[moved - 1]}", sentence(machining.REASONS[name])))
    below = page.pairs(EDGE + 90, y + 1, rows, PAGE[0] - 2 * EDGE - 90, 23)
    page.said += [f"A recommendation, tried in a simulated cut. How it is cut is the shop's choice. Sizes and tolerances: on [the drawing](../drawings/{cam.step_file(name).stem}.pdf).", of_part, facts(rows), f"## The {'clampings' if n > 1 else 'clamping'}"]
    page.row = [of_part.replace("520", "140"), f"[{name[0].upper() + name[1:]}]({{slug}}.md)", line["where it goes"], by(block[1] - block[0]), str(moved), f"{result['minutes']:.0f} min"]
    y = max(y + 72, below + 2)
    # the clampings side by side
    gap = 5.0
    wide = (PAGE[0] - 2 * EDGE - (n - 1) * gap) / n
    high = min(tall, wide * pictures[0].shape[0] / pictures[0].shape[1])
    y = page.key(EDGE, y, [(tone(cam.FRESH), "cut in this clamping"), (tone(cam.THERE), "the part from before"), (tone(cam.STOCK), "still to be cut away"), ((.55, .66, .86), "jaws, screws"), ((.62, .63, .66), "what it lies on")] + [((.86, .78, .64), "board")] * any(c["board"] for c in job["clampings"])) + 1
    tops, ends, shots, steps = [], [], [], []
    for k, c in enumerate(job["clampings"]):
        tops.append(page.title(EDGE + k * (wide + gap), y, f"{numbered(job['clampings'])[k]}. Tool over {c['side'] if n < 3 else c['side'].split(',')[0]}", wide))
    y = max(tops) + .5
    for k, (c, image) in enumerate(zip(job["clampings"], pictures)):
        x = EDGE + k * (wide + gap)
        page.picture(image, x, y, wide, high)
        shots.append(page.cut(f"clamping-{numbered(job['clampings'])[k]}", x - 1, y, wide + 2, high, min(460, 880 // n - 28)))
        at = page.text(x, y + high + 2, "Held: " + c["held"] + ".", 8.5, wide) + 2
        rows = in_words(c, [times["steps"][f"{k + 1}-{i}"]["seconds"] for i in range(1, len(c["steps"]) + 1)])
        steps += [[numbered(job["clampings"])[k] if not i else "", what, tool, f"{max(took / 60, .1):.1f}"] for i, (what, tool, took) in enumerate(rows)]
        small = 8.0 if n < 3 and len(rows) < 13 else 7.2 if n < 4 and len(rows) < 17 else 6.4
        for what, tool, took in rows:
            page.text(x, at, what, small)
            page.text(x + wide * (.40 if n < 3 else .47), at, tool, small, colour=GREY)
            at = page.text(x + wide, at, f"{max(took / 60, .1):.1f}{' min' * (n < 3)}", small, colour=GREY, across="right") + .5
        ends.append(at)
    y = max(ends) + 3
    page.said += ["Orange is cut in this clamping, light grey is the part from before, dark grey still to be cut away. Blue are the jaws or screws, mid grey is what the part lies on"
                  + (", and brown a board under it." if any(c["board"] for c in job["clampings"]) else "."),
                  alike([f"{i}. Tool over {c['side']}" for i, c in zip(numbered(job["clampings"]), job["clampings"])], shots, [f"Held: {c['held']}." for c in job["clampings"]]),
                  "## The steps", beside(["Clamping", "What", "Tool", "Minutes"], *steps),
                  "## Cut last, and what it has to be true to", sentence(last), "## What else the shop should know", sentence(more)]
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


ROUND = 1.0                 # degrees: a round slope of 45 degrees is drawn in flat triangles, and some of them come out up to 0.7 flatter


def hanging(tri, up, steepest, layer):
    """What hangs flatter than the printer can do without support: patches of triangles, each with its area, how wide it is at its narrowest, and which of its triangles
    see the bed below them."""
    cross = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    area = np.linalg.norm(cross, axis=1) / 2
    down, floor = -(cross @ up) / np.maximum(2 * area, 1e-12), (tri @ up).min()
    k = np.flatnonzero((down > np.cos(np.radians(steepest - ROUND))) & ((tri @ up).max(1) > floor + layer + 1e-3) & (area > 1e-6))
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


def reach(tri, at, ways, flat):
    """How far each point sees along each of the ways, all of them level, before it meets the part's skin: a row for each way. `flat`: two level directions and the
    upright one. The part is cut at the point's height, to a twentieth of a mm, and what is left is lines in a plane."""
    tri, at, ways = tri @ flat.T, at @ flat.T, ways @ flat.T[:, :2]
    far, highs = np.full((len(ways), len(at)), np.inf), np.round(at[:, 2] * 20) / 20 + .003
    for high in np.unique(highs):
        near = tri[(tri[..., 2].min(1) < high) & (tri[..., 2].max(1) > high)]
        if not len(near):
            continue
        ends = []
        for i in range(3):
            p, q = near[:, i], near[:, (i + 1) % 3]
            cut = (p[:, 2] < high) != (q[:, 2] < high)
            k = np.where(cut, (high - p[:, 2]) / np.where(cut, q[:, 2] - p[:, 2], 1), 0)
            ends.append((cut, p[:, :2] + k[:, None] * (q - p)[:, :2]))
        a = np.where(ends[0][0][:, None], ends[0][1], ends[1][1])
        b = np.where(ends[2][0][:, None], ends[2][1], ends[1][1])
        mine, e = np.flatnonzero(highs == high), b - a
        s = a[None] - at[mine, None, :2]
        for w, d in enumerate(ways):
            det = d[1] * e[:, 0] - d[0] * e[:, 1]
            det = np.where(np.abs(det) < 1e-9, np.nan, det)
            t = (s[..., 1] * e[:, 0] - s[..., 0] * e[:, 1]) / det
            on = (d[0] * s[..., 1] - d[1] * s[..., 0]) / det
            far[w, mine] = np.where((t > 0) & (on > -1e-6) & (on < 1 + 1e-6), t, np.inf).min(1)
    return far


def bridged(tri, patch, up, layer, line):
    """Which of a hanging patch's triangles the print carries by itself: with something under the ceiling's two ends, all in one direction and no further apart than a
    bridge reaches, or no further than half a line away from what holds them. And the widest such bridge. "Under" is one layer below; and the ceiling has to run on
    until there, not end in the air before it, unless it is the round roof of a hole or a groove, which closes a little with each layer."""
    at, first = patch.mean(1), np.roll(np.abs(up), 1)
    flat = np.array([first, np.cross(up, first), up])
    ways = np.array([s * (first * np.cos(w) + flat[1] * np.sin(w)) for w in np.radians(range(0, 180, 15)) for s in (1, -1)])
    cross = np.cross(patch[:, 1] - patch[:, 0], patch[:, 2] - patch[:, 0])
    area = np.linalg.norm(cross, axis=1) / 2
    lean = (-(cross @ up) / np.maximum(2 * area, 1e-12)).round(3)
    round_ = (lean < .999) & (len(np.unique(lean[lean < .999])) > 3)
    under, over = reach(tri, at - .9 * layer * up, ways, flat), reach(tri, at + layer / 4 * up, ways, flat)
    sides = np.where(round_ | (under <= over + line), under, np.inf)
    beside, wide = sides.min(0) <= line / 2, sides[0::2] + sides[1::2]
    best = np.argmax([area[w <= SHORT].sum() for w in wide])
    held = wide[best] <= SHORT
    return held | beside, float(wide[best][held].max()) if held.any() else 0.0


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
    whole, edges, tri = tri, draw.lines(draw.mesh(tri)[1]), finer(tri, 1.5)
    floor, high = min(lo @ up, hi @ up), abs((hi - lo) @ up)
    page, line, y = begin(name, "making sheet, printed")
    y = page.text(EDGE, y + .5, "How it lies on the bed, what hangs, and what the checker of the owner's rules for printed parts says.", 8.5, PAGE[0] - 2 * EDGE, GREY) + 3
    if name.startswith("skin, "):
        open_ = f"The skin is still being worked on: this is the piece as drawn on {drawn_on(name)}, and it may change."
        page.said.append(open_)
        y = page.text(EDGE, y - 2.5, open_, 8.5, PAGE[0] - 2 * EDGE, GREY) + 3
    # what hangs: a bridge carries itself; what is held at one end only gets support where the bed is below it, and where the part itself is, nothing
    bed, gaps, lost, posts, warm = 0.0, [], 0.0, [], np.zeros(len(tri), int)
    for patch in hanging(tri, up, printer["steepest"], printer["layer"]):
        t = tri[patch["tri"]]
        area = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) / 2
        carried, wide = bridged(whole, t, up, printer["layer"], printer["line"])
        if patch["narrow"] < printer["line"]:
            continue
        if area[~carried].sum() < FREE:
            carried[:] = True
        sees = ~carried & np.array([probe.free(q.mean(0) - .05 * up, -up) for q in t])
        bed, lost = bed + area[sees].sum(), lost + area[~sees & ~carried].sum()
        warm[patch["tri"]] = np.where(carried, 2, np.where(sees, 1, 3))
        posts += list(t[sees])
        if area[carried].sum() > 1:
            gaps.append((float(area[carried].sum()), wide))
    first = np.roll(np.abs(up), 1)
    right = first if abs((hi - lo) @ first) >= abs((hi - lo) @ np.cross(up, first)) else np.cross(up, first)
    middle, colours = (lo + hi) / 2, {0: (.84, .85, .87), 1: (.95, .57, .24), 2: (.98, .82, .35), 3: (.80, .12, .10)}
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
    shots = [page.cut("on-the-bed", EDGE - 1, y, 122, tall, 520), page.cut("from-below", EDGE + 123, y, PAGE[0] - 2 * EDGE - 122, tall, 290)]
    page.text(EDGE, y + tall + 1, "On the bed, as it is printed. One square is 10 mm", 8, colour=GREY)
    page.text(EDGE + 124, y + tall + 1, "The same seen from below", 8, colour=GREY)
    y = page.key(EDGE, y + tall + 7, [(colours[1], "held at one end: gets support from the bed"), (colours[2], "held on both sides: the printer bridges it"), (colours[3], "nothing holds it")]) + 3
    half = (PAGE[0] - 2 * EDGE - 8) / 2
    top = y
    y = page.title(EDGE, top, "The print", half)
    base = [t for t in tri if ((t @ up) < floor + 1e-3).all()]
    foot = sum(np.linalg.norm(np.cross(t[1] - t[0], t[2] - t[0])) / 2 for t in base)
    rows = [("Place", line["where it goes"]), ("Pieces", pieces(line)), ("Material", line["how"].removeprefix("printed here, ")), ("Size", by(hi - lo)), ("Height", f"{high:.4g} mm, {round(high / printer['layer'])} layers of {printer['layer']} mm"),
            ("On the bed", f"{foot / 100:.1f} cm²"), ("Weighs", f"about {weighs(solids.volume(shape) / 1000 * ABS * FILL)}, without support"),
            ("Profile", f"{printer['walls']} walls, {printer['top_and_bottom']} layers above and below, {printer['infill']}")]
    left = page.pairs(EDGE, y, rows, half, 21)
    page.said += [beside(["On the bed, as it is printed. One square is 10 mm", "The same seen from below"], shots),
                  "Orange is held at one end and gets support from the bed, yellow is held on both sides and bridged by the printer, red is held by nothing.", facts(rows),
                  "## How it lies, and what needs support", sentence(line["note"])]
    x = EDGE + half + 8
    y = page.title(x, top, "How it lies, and what needs support", half)
    y = page.text(x, y, sentence(line["note"]), 8.5, half) + 1.5
    flat = f"flatter than {printer['steepest']} degrees"
    def also(words, colour=DARK):
        page.said.append(words)
        return page.text(x, y, words, 8.5, half, colour) + 1.5
    y = also(f"Measured: {bed:.0f} mm² hang over the bed, {flat}, and need support from it." if bed else f"Measured: nothing larger than {FREE:.0f} mm² hangs over the bed, so it needs no support.")
    if gaps:
        y = also(f"The printer bridges {sum(a for a, _ in gaps):.0f} mm² in {len(gaps)} place{'s' * (len(gaps) > 1)}, at most {max(g for _, g in gaps):.0f} mm from side to side.")
    if lost:
        y = also(f"{lost:.0f} mm² hang over the part itself, {flat}, and nothing holds them: support grows from the bed only. To be drawn differently.", RED)
    y = max(y, left) + 3
    y = page.title(EDGE, y, "What the checker says", PAGE[0] - 2 * EDGE)
    verdict = next(s.split()[1] for s in checked["said"] if s.strip().startswith("VERDICT"))
    says = {"FAIL": "Fails: it would not come out as drawn.", "WARN": "Prints. Look at these on purpose:", "PASS": "Passes."}[verdict]
    page.said += ["## What the checker says", says]
    page.row = [shots[0].replace("520", "140"), f"[{(called := called_(name, line))[0].upper() + called[1:]}]({{slug}}.md)", line["where it goes"], f"{round(float(high), 1):g} mm", f"{bed:.0f} mm²" if bed else "none", {"FAIL": "fails", "WARN": "passes, with notes", "PASS": "passes"}[verdict]]
    listed = []
    y = page.text(EDGE, y, says, 10, colour=GREEN if verdict == "PASS" else RED if verdict == "FAIL" else DARK, weight="bold") + 1
    for said in checked["said"]:
        kind, _, words = said.strip().partition(" ")
        if kind in ("FAIL", "WARN"):
            page.text(EDGE, y, {"FAIL": "fault", "WARN": "look at"}[kind], 8.5, colour=RED if kind == "FAIL" else GREY, weight="bold")
            if words.startswith("overhangs"):                    # without its third figure: that counts from upright, not from level as it says
                words = "slopes flatter than 45 degrees, which the slicer will support: " + "; ".join(f"{a} mm² at {h} mm height" for h, a in re.findall(r"\(([\d.]+), (\d+), \d+\)", words))
            words = re.sub(r"\(([\d.]+(?:, [\d.]+)+)\)", lambda m: m[1].replace(", ", " / "), words)          # its lists, readable
            words = re.sub(r"\{([\d.]+: \d+(?:, [\d.]+: \d+)*)\}", lambda m: ", ".join(f"{n} x Ø{float(d):g}" for d, n in re.findall(r"([\d.]+): (\d+)", m[1])), words)      # {19.0: 1}
            words = sentence(re.sub(r" -- (\w)", lambda m: ". " + m[1].upper(), re.sub(r"[\[\]]", "", words)))
            listed.append(f"- {'**Fault:** ' if kind == 'FAIL' else ''}{words}")
            y = page.text(EDGE + 16, y, words, 8.5, PAGE[0] - 2 * EDGE - 16) + .9
    page.said += ["\n".join(listed)] * bool(listed)
    finish(page, name, "Written by script from the drawn part.")


# ---------------------------------------------------------------- turned

def turned(name):
    how = next(p for p in tomllib.loads((solids.CAD / "turning.toml").read_text(encoding="utf-8")).values() if p["name"] == name)
    shape, draw, along = solids.step(cam.step_file(name)), cam.scene_tools(), cam.unit("+" + how["axis"])
    tri = mill.triangles(shape)
    lo, hi = tri.reshape(-1, 3).min(0), tri.reshape(-1, 3).max(0)
    middle, long, round_, flat = (lo + hi) / 2, float((hi - lo) @ along), how["axis"] == "z", "up" in how
    up = np.array([0, 1, 0]) if round_ else cam.unit(how.get("up", "+z"))
    holes = [h for h in solids.Probe(shape).rounds() if h["whole"]]
    if flat:                                                                # a small plate with one hole: cut through that hole, not through its middle
        middle = middle + ((holes[0]["at"] - middle) @ np.cross(along, up)) * np.cross(along, up)
    front = np.cross(along, up)
    page, line, y = begin(name, "making sheet, " + ("turned" if round_ else "milled" if flat else "sawn"), how.get("called"))
    y = page.text(EDGE, y + .5, "A recommendation. How it is cut is the shop's choice. Tolerances: on the drawing.", 8.5, PAGE[0] - 2 * EDGE, GREY) + 4
    part, edges = draw.mesh(tri)
    whole = cropped(draw.shot([draw.actor(part, (.84, .85, .87)), draw.lines(edges)], up, along, middle, lean=(-.55, .75, .5))[0])[0]
    # cut in half along its middle, the front half taken away
    far = 2 * float(np.linalg.norm(hi - lo))
    half = mill.triangles(solids.cut(shape, solids.block(middle + far / 2 * front, np.eye(3), [far] * 3)))
    level = np.abs((half - middle) @ front).max(1) < 1e-3
    marks = [middle + s * long / 2 * along + q * up * abs(float((hi - lo) @ up)) / 2 for s in (-1, 1) for q in (-1, 1)]
    actors = [draw.actor(draw.mesh(half[k])[0], c) for k, c in ((level, (.98, .82, .60)), (~level, (.84, .85, .87)))] + [draw.lines(draw.mesh(half)[1])]
    cut, places, _ = draw.shot(actors, up, along, middle, lean=(0, 1, 0), marks=marks)
    cut, places = cropped(cut, places)
    page.picture(whole, EDGE, y, 62, 62)
    at = page.picture(cut, EDGE + 74, y + 8, PAGE[0] - 2 * EDGE - 82, 40)
    (left, low), (_, high), (right, _), _ = [at(p) for p in places]
    x_of = lambda t: left + (right - left) * (t / long)                       # t counts along the part from its lower end
    def size(a, b, y, words):
        page.axes.annotate("", (x_of(b), y), (x_of(a), y), arrowprops=dict(arrowstyle="<->", color=GREY, lw=.8, shrinkA=0, shrinkB=0))
        for t in (a, b):
            page.axes.plot([x_of(t)] * 2, [min(y - 1, low), max(y + 1, low)] if y > low else [y - 1, high], color=GREY, lw=.4)
        page.text((x_of(a) + x_of(b)) / 2, y + (1 if y > low else -4.2), words, 8, across="center")
    size(0, long, high - 5, f"{long:.4g}")
    if round_:
        bores, bodies = [round(2 * h["r"], 3) for h in holes], {}
        for face in solids.faces(shape):                                    # from the surfaces themselves: a mesh is some hundredths off
            surface = solids.BRepAdaptor_Surface(face)
            if str(surface.GetType()).endswith("Cylinder") and (d := round(2 * surface.Cylinder().Radius(), 3)) not in bores:
                t = (mill.triangles(face).reshape(-1, 3) - middle) @ along + long / 2
                bodies[round(float(t.min()), 1), round(float(t.max()), 1)] = d
        for (a, b), d in sorted(bodies.items()):
            size(a, b, low + 5, f"Ø{d:.5g}" + (f", {b - a:.4g} long" if len(bodies) > 1 and b - a > 20 else ""))
    elif flat:                                                              # how thick at both ends
        for s in (0, 1):
            end = tri.reshape(-1, 3)[np.abs((tri.reshape(-1, 3) - (hi if s else lo)) @ along) < .01] @ up
            page.text(x_of(s * long) + (2 if s else -2), (high + low) / 2, f"{end.max() - end.min():.3g}", 8, across="left" if s else "right")
    else:
        a, b = sorted(float((h["at"] - lo) @ along) for h in holes)
        size(a, b, low + 5, f"{b - a:.4g}")
    kinds = {}
    for h in holes:
        kinds.setdefault((cam.TAP.get(round(2 * h["r"], 1), f"Ø{2 * h['r']:.3g}"), round(2 * h["r"], 1), round(float(h["height"]), 1)), []).append(h)
    shots = [page.cut("part", EDGE - 1, y, 64, 61, 280), page.cut("cut", EDGE + 68, y, PAGE[0] - 2 * EDGE - 66, 61, 520)]
    through_ = "Cut through the hole" if flat else "Cut through the middle"
    page.text(EDGE + 74, y + 62, through_, 8, colour=GREY)
    page.text(EDGE, y + 62, "The part", 8, colour=GREY)
    y += 72
    grams = solids.volume(shape) / 1000 * DENSITY[next((k for k in ("6061", "POM") if k in line["how"]), "steel")]
    through = float((hi - lo) @ up)
    rows = [("Place", line["where it goes"]), ("Pieces", pieces(line)), ("Material", line["how"].removeprefix("turned, ").removeprefix("CNC, ")), ("Cut from", how["stock"]), ("Weighs", weighs(grams))]
    if flat:
        across = np.abs(np.cross(along, up))
        rows += [("Size", by(hi - lo)), ("Hole", " and ".join(f"Ø{2 * h['r']:.3g}" for h in sorted(holes, key=lambda h: h["r"])) + ", one behind the other, "
                  f"{abs(float((holes[0]['at'] - (lo + hi) / 2) @ across)):.1g} beside the middle")]
    elif holes:
        rows.append(("Threads", "; ".join(f"{len(v)} x {k}, drilled {d:g}" + (" right through" if not round_ and deep >= through - .1 else f", {deep:.3g} deep") for (k, d, deep), v in kinds.items())))
    if round_:                                                              # flats beside the axis: how far across, and where along the part
        flats = {}
        for face in solids.faces(shape):
            surface = solids.BRepAdaptor_Surface(face)
            if str(surface.GetType()).endswith("Plane"):
                p = mill.triangles(face).reshape(-1, 3) - middle
                if np.ptp(p @ along) > .1:
                    away = np.array([getattr(surface.Plane().Axis().Direction(), k)() for k in "XYZ"])
                    t = p @ along + long / 2
                    flats.setdefault((round(2 * abs(float(p[0] @ away)), 2), round(float(np.ptp(t)), 1), round(min(float(t.min()), long - float(t.max())), 1)), []).append(face)
        rows += [("Flats", f"{len(f)}, {a:g} across, {b:g} long, " + ("from one end" if c < .05 else f"beginning {c:g} from one end")) for (a, b, c), f in flats.items()]
    y = page.pairs(EDGE, y, rows, PAGE[0] - 2 * EDGE) + 3
    n, called = len(how["clamping"]), how.get("called", name)
    page.said += [f"A recommendation. How it is cut is the shop's choice. Tolerances: on [the drawing](../drawings/{cam.step_file(name).stem}.pdf).", beside(["The part", through_], shots), facts(rows), f"## The {'clampings' if n > 1 else 'clamping'}",
                  beside([f"{k}. {sentence(c['held'])[:-1]}" for k, c in enumerate(how["clamping"], 1)], ["<br>".join(c["steps"]) for c in how["clamping"]]),
                  "## What it has to be true to", sentence(how["last"]), "## What else the shop should know", sentence(how["more"])]
    page.row = [shots[0].replace("280", "140"), f"[{called[0].upper() + called[1:]}]({{slug}}.md)", line["where it goes"], how["stock"], str(n)]
    wide, tops = (PAGE[0] - 2 * EDGE - 8 * (n - 1)) / n, []
    for k, c in enumerate(how["clamping"]):
        x = EDGE + k * (wide + 8)
        q = page.title(x, y, f"{k + 1}. {sentence(c['held'])[:-1]}", wide)
        for step in c["steps"]:
            q = page.text(x, q, step, 8.5, wide) + .5
        tops.append(q)
    y = page.title(EDGE, max(tops) + 3, "What it has to be true to", PAGE[0] - 2 * EDGE)
    y = page.text(EDGE, y, sentence(how["last"]), 8.5, PAGE[0] - 2 * EDGE) + 2.5
    y = page.title(EDGE, y, "What else the shop should know", PAGE[0] - 2 * EDGE)
    page.text(EDGE, y, sentence(how["more"]), 8.5, PAGE[0] - 2 * EDGE)
    finish(page, name, "Written by script from the drawn part.")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    cut = {p["name"] for p in tomllib.loads((solids.CAD / "clampings.toml").read_text(encoding="utf-8")).values()}
    prints = {p["name"] for p in tomllib.loads((solids.CAD / "printing.toml").read_text(encoding="utf-8")).values() if "name" in p}
    spun = {p["name"] for p in tomllib.loads((solids.CAD / "turning.toml").read_text(encoding="utf-8")).values()}
    if sys.argv[1:] == ["current"]:
        left = behind()
        print("".join(f"FAIL  {q}\n" for q in left) + f"{len(made())} pages in docs/making-sheets, {sum(f.stat().st_size for f in DOCS.iterdir()) / 1e6:.1f} MB\nVerdict: {'FAIL' if left else 'pass'}")
        return 1 if left else 0
    bad = 0
    for name in sys.argv[1:] or sorted(cut) + sorted(prints) + sorted(spun):
        try:
            if name not in cut | prints | spun:
                raise cam.NotNow("unknown", "neither CAD/clampings.toml, CAD/printing.toml nor CAD/turning.toml has it")
            (milled if name in cut else printed if name in prints else turned)(name)
        except cam.NotNow as e:
            bad += 1
            for kind in ("pdf", "png"):
                (SHEETS / f"{cam.slug(name)}.{kind}").unlink(missing_ok=True)
            print(f"{name}: no sheet, {e}")
    tidy()
    if made():
        first_page()
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
