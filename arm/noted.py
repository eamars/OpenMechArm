"""What was made from what: each script notes it by itself, as it runs. Nobody keeps a list. Why it is done so: docs/developments_plans/ADR-010-what_follows_from_what.

    python arm/noted.py CAD/part_pictures.py lock-switch        runs the script and notes which files of the repo it, and what it starts, has read and written
    python arm/noted.py                                         has every picture on the pages its maker noted, and is it the one that was made then?
    python behind.py                                            what is behind by now, here as everywhere

What a script prints is kept as well, once a page has a figure from it (arm/pages.py).

The notes lie in arm/notes, one file for each run, and git keeps them: what was run, each file that it wrote and each that it read, with a mark by which a change is seen. A comment or a line end
changes no mark. A picture gets 256 colours: it looks the same and weighs a third; those in ALL_COLOURS keep theirs. One that came out the same to the eye as the old one is left as it was. One that did not lies beside its old one in
out/noted, for a look: no script can tell whether it is still a good picture.

Pictures that no script makes by itself stand in arm/notes/others.toml, each with the reason.

Some pictures come about in several steps, with files in out/ between them, and one of the steps is Fusion's. Each step is run by this program. It keeps in out/noted/steps.json from what each file in
out/ was made, and the next step takes that over. Fusion's script writes down the same beside its pictures (film/film_fusion.py, drawn.json).

A file that a library opens by itself, past Python, is not heard. So whoever has it read a file of ours says so before: sys.audit("open", path, "r", 0).
"""

from __future__ import annotations

import ast
import fnmatch
import hashlib
import importlib.util
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import tomllib
from functools import lru_cache
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [p for p in (str(REPO / "arm"),) if p not in sys.path]

from workers import starts  # noqa: E402

NOTES, OTHERS, BESIDE = REPO / "arm" / "notes", REPO / "arm" / "notes" / "others.toml", REPO / "out" / "noted"
SUMS = ("out/noted/", "out/software/lock-sums.json", "out/software/outline-")        # the notes' own files, and sums that are kept with a mark of what they were made from: those files are heard each time
FUSION = "film/film_fusion.py, shots"
STEPS = BESIDE / "steps.json"                                  # {file in out/: [its content's mark, {file of the repo: its mark}, [the steps up to it]]}
PICTURES = ("docs/pictures/", "docs/developments_plans/")      # the manual and the pages on how each part is made have checks of their own
SHOWS = (".png", ".jpg", ".svg")
ALL_COLOURS = ("docs/pictures/arm.png",)                       # large and light: with 256 its skin gets a speckle
STARTS = ("arm/start/", "arm/notes/", "arm/noted.py", "arm/workers.py")         # how a script is started changes nothing that it makes
AREAS = {"CAD": "mechanical design", "toolpath": "mechanical design", "Hardware": "electronics", "film": "software", "sim": "software"}


@lru_cache
def ours():
    """Every file that git keeps or would keep, by its name in small letters, as Windows does not tell them apart."""
    listed = subprocess.run(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"], cwd=REPO, capture_output=True, check=True).stdout.decode("utf-8")
    return {f.lower(): f for f in listed.split("\0") if f}


@lru_cache
def mark(name):
    """By which a change is seen, or None when the file is gone."""
    file = REPO / name
    if not file.is_file():
        return None
    data = file.read_bytes().replace(b"\r\n", b"\n")
    if name.endswith(".py"):
        tree = ast.parse(data)
        for n in ast.walk(tree):                                # its words for a reader
            if isinstance(n, (ast.Module, ast.ClassDef, ast.FunctionDef)) and n.body and isinstance(n.body[0], ast.Expr) and isinstance(getattr(n.body[0], "value", None), ast.Constant):
                n.body[0].value.value = ""
        data = ast.dump(tree).encode()
    elif name.endswith(".toml"):
        data = repr(tomllib.loads(data.decode("utf-8"))).encode()
    return hashlib.sha256(data).hexdigest()[:12]


def notes():
    return {f.stem: json.loads(f.read_text(encoding="utf-8")) for f in sorted(NOTES.glob("*.json"))}


def others():
    return tomllib.loads(OTHERS.read_text(encoding="utf-8"))["picture"]


def pictures():
    return [f for f in sorted(ours().values()) if f.startswith(PICTURES) and f.endswith(SHOWS) and (REPO / f).is_file()]


def looks_as(old, new):
    """Whether one sees a difference between two pictures, by the rule of CAD/manual.py."""
    import numpy as np
    from PIL import Image
    a, b = (np.asarray(Image.open(io.BytesIO(x)).convert("RGB")).astype(int) for x in (old, new))
    return a.shape == b.shape and (np.abs(a - b).max(axis=2) > 32).sum() < 30


def light(picture, all_colours=False):
    """With 256 colours, as a PNG, or with all of them. The colours are chosen for the picture and mixed point by point: with neither, a small red wire turns brown, and soft light on a table breaks into rings."""
    from PIL import Image
    im, out = Image.open(io.BytesIO(picture)), io.BytesIO()
    if im.mode != "P" and not all_colours:
        im = im.convert("RGB")
        im = im.quantize(palette=im.quantize(256, Image.Quantize.MAXCOVERAGE, kmeans=3), dither=Image.Dither.FLOYDSTEINBERG)
    im.save(out, "PNG", optimize=True)
    return out.getvalue()


def beside(name, old, new):
    from PIL import Image
    a, b = (Image.open(io.BytesIO(x)).convert("RGB") for x in (old, new))
    both = Image.new("RGB", (a.width + b.width + 20, max(a.height, b.height)), "white")
    both.paste(a, (0, 0)), both.paste(b, (a.width + 20, 0))
    BESIDE.mkdir(parents=True, exist_ok=True)
    both.save(BESIDE / name.replace("/", "-"))
    return (BESIDE / name.replace("/", "-")).relative_to(REPO).as_posix()


def content(file):
    return hashlib.sha256(Path(file).read_bytes()).hexdigest()[:16]


def joined(of, more):
    """Adds these files with their marks. In words what cannot be: two steps that have read two different states of one file."""
    return [f"{f}: has changed between two of the steps. Run them again, one after the other" for f, m in more.items() if of.setdefault(f, m) != m]


def before(files):
    """From what these files in out/ were made: ({file of the repo: its mark then}, the steps that made them, what cannot be told, in words)."""
    steps, of, first, unsure = json.loads(STEPS.read_text(encoding="utf-8")) if STEPS.is_file() else {}, {}, [], []
    drawn = {}
    for f in sorted(files):
        if (at := (REPO / f).parent) not in drawn:             # Fusion's own word on the pictures of one folder
            told = at / "drawn.json"
            drawn[at] = json.loads(told.read_text(encoding="utf-8")) if told.is_file() else None
        if drawn[at] is None:
            sources = {f: None}
        elif (group := drawn[at]["pictures"].get(Path(f).name)) is None:
            unsure.append(f"{f}: drawn in Fusion before it wrote down from what")
            continue
        else:
            sources = drawn[at]["from"][group]
        for s, was in sources.items():
            if s not in steps or not (REPO / s).is_file() or content(REPO / s) != steps[s][0]:
                unsure.append(f"{s}: not made by a step that arm/noted.py ran")
            elif was not in (None, steps[s][0]):
                unsure.append(f"{f}: drawn in Fusion from an older {s}. Take the old drawings away and draw them again ({FUSION})")
            else:
                unsure += joined(of, steps[s][1])
                first += steps[s][2]
        first += [FUSION] * (drawn[at] is not None)
    first = list(dict.fromkeys(first))
    return of, [s for s in first if s != FUSION] + [FUSION] * (FUSION in first), list(dict.fromkeys(unsure))


def again(note):
    """What makes it again, in the order in which it has to run."""
    first = note.get("first", ())
    said = ", then ".join(f"python arm/noted.py {s}" for s in (*(s for s in first if s != FUSION), note["run"]))
    return said + (f", which says whether Fusion has to draw them first ({FUSION})" if FUSION in first else "")


def heard(folder):
    """(read, written), the files of the repo and those in out/, from what every program of the run has written down."""
    read, wrote = set(), set()
    for line in (line for f in Path(folder).glob("*.txt") for line in f.read_text(encoding="utf-8").splitlines()):
        what, path = line.split(" ", 1)
        if "__pycache__" in path and what == "read":
            path = importlib.util.source_from_cache(path)
        here = os.path.relpath(path, REPO).replace("\\", "/") if path[:1].lower() == str(REPO)[:1].lower() else ""
        if (name := ours().get(here.lower(), here if here.startswith("out/") else "")) and not name.startswith((*STARTS, *SUMS)):
            (read if what == "read" else wrote).add(name)
    return read - wrote, wrote


def put(file, data):
    """Writes a file that was written a moment ago: Windows refuses that for as long as another program looks at it."""
    for _ in range(50):
        try:
            return file.write_bytes(data)
        except OSError:
            time.sleep(0.1)
    return file.write_bytes(data)


def changed(note):
    """What that run has read and is another file by now."""
    return [f for f, was in note["read"].items() if mark(f) != was]


def run(command):
    """Runs a script and notes it. Returns its exit code."""
    import pages
    was, said = {f: (REPO / f).read_bytes() for f in pictures()}, []
    with tempfile.TemporaryDirectory() as folder:
        env = starts({**os.environ, "NOTED": folder, "PYTHONIOENCODING": "utf-8", "PYTHONUNBUFFERED": "1"})
        with subprocess.Popen([sys.executable, *command], cwd=REPO, env=env, stdout=subprocess.PIPE, text=True, encoding="utf-8", errors="replace") as program:
            for line in program.stdout:
                print(line, end="", flush=True)
                said.append(line.rstrip())
        if code := program.returncode:
            print(f"It ended with exit code {code}, so nothing is noted")
            return code
        ours.cache_clear()
        read, wrote = heard(folder)
    between = {f for f in read | wrote if f.startswith("out/")}
    read, wrote, between = read - between, wrote - between, (read & between, {f for f in wrote & between if (REPO / f).is_file()})
    script = Path(command[0]).resolve().relative_to(REPO).as_posix()
    mark.cache_clear()
    of, first, unsure = before(between[0])
    unsure += joined(of, {f: mark(f) for f in read | {script}})
    if between[1] and not unsure:
        steps = json.loads(STEPS.read_text(encoding="utf-8")) if STEPS.is_file() else {}
        steps |= {f: [content(REPO / f), of, [*first, " ".join([script, *command[1:]])]] for f in between[1]}
        STEPS.parent.mkdir(parents=True, exist_ok=True)
        STEPS.write_text(json.dumps(steps), encoding="utf-8")
    said = said if script in {source for _, _, _, source, _ in pages.links()} else []
    if said and not wrote:
        unsure = []                                             # what cannot be told is only from what a file in out/ was made
    for u in unsure[:4]:
        print(f"Cannot be told: {u}" + (f", and {len(unsure) - 4} more" if u == unsure[3:4] else ""))
    if not wrote and not said:
        print(f"{len(between[1])} files in out/ noted for the next step" if between[1] and not unsure else "It wrote nothing that can be noted")
        return 0
    if said:
        print("What it said is noted, as a page has a figure from it")
    for name in sorted(wrote):
        file = REPO / name
        if name.endswith(".png"):
            full = file.read_bytes()
            now = light(full, name in ALL_COLOURS)
            if name in was and any(looks_as(was[name], new) for new in (full, now)):
                put(file, light(was[name], name in ALL_COLOURS))
                print(f"{name}: looks as before")
                continue
            put(file, now)
        same = name in was and was[name].replace(b"\r\n", b"\n") == file.read_bytes().replace(b"\r\n", b"\n")
        print(f"{name}: " + ("as before" if same else f"has changed. Look at the old one beside the new one: {beside(name, was[name], file.read_bytes())}" if name in was and name.endswith(".png")
                             else "has changed" if name in was else "written"))
    if unsure:
        print("So nothing is noted. Every step before this one has to be run by arm/noted.py as well")
        return 1
    mark.cache_clear()
    note = {"run": " ".join([script, *command[1:]]), **({"first": first} if first else {}), "wrote": {f: mark(f) for f in sorted(wrote)}, "read": dict(sorted(of.items())), **({"said": said} if said else {})}
    (NOTES / f"{re.sub(r'[^A-Za-z0-9]+', '-', note['run'].replace('.py', '')).strip('-')}.json").write_text(json.dumps(note, indent=1) + "\n", encoding="utf-8", newline="\n")
    open_now = subprocess.run(["git", "status", "--porcelain", "-z", "--no-renames"], cwd=REPO, capture_output=True).stdout.decode("utf-8").split("\0")
    if open_ := sorted({c[3:] for c in open_now} & set(note["read"])):
        print(f"Made from files that are not committed yet: {', '.join(open_[:4])}{f' and {len(open_) - 4} more' if len(open_) > 4 else ''}. In git what was made from them belongs beside them, not before them")
    return 0


def behind(area, fusion=False):
    """What was made from files that are others by now, in words, for the scripts of one area: the pictures that Fusion draws, or the others."""
    out = []
    for note in notes().values():
        script = note["run"].split()[0]
        if AREAS.get(script.split("/")[0], "mechanical design") != area or (FUSION in note.get("first", ())) != fusion:
            continue
        if (new := changed(note)) and note["wrote"]:
            some = lambda names, most: ", ".join(names[:most]) + (f" and {len(names) - most} more" if len(names) > most else "")
            out.append(f"{some(list(note['wrote']), 6)}: made before the last change of {some(new, 3)}: {again(note)}")
    return out


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    if sys.argv[1:]:
        return run(sys.argv[1:])
    wrong, made, all_ = [], {}, pictures()
    for note in notes().values():
        for f, was in note["wrote"].items():
            made.setdefault(f, []).append(note["run"])
            if mark(f) != was:
                wrong.append(f"{f} is {'gone' if mark(f) is None else 'not the one that its script made'}: python arm/noted.py {note['run']}")
    listed = {f: o for o in others() for f in all_ if any(fnmatch.fnmatch(f, w) for w in o["files"])}
    wrong += [f"{w}, in arm/notes/others.toml, is no picture" for o in others() for w in o["files"] if not any(fnmatch.fnmatch(f, w) for f in all_)]
    wrong += [f"{f} is made by {' and by '.join(runs)}" for f, runs in made.items() if len(runs) > 1]
    wrong += [f"{f} has a script, {made[f][0]}, and stands in arm/notes/others.toml as well" for f in all_ if f in made and f in listed]
    wrong += [f"{f}: nobody knows from what it is made. Run its script by arm/noted.py, or say in arm/notes/others.toml how it was made" for f in all_ if f not in made and f not in listed]
    for w in wrong:
        print("FAIL ", w)
    by = {}
    for o in listed.values():
        by[o["how"]] = by.get(o["how"], 0) + 1
    print(f"Verdict: {'FAIL' if wrong else 'pass'}: of {len(all_)} pictures {sum(f in made for f in all_)} noted by the script that made them; " + ", ".join(f"{n} {how}" for how, n in by.items()))
    return 1 if wrong else 0


if __name__ == "__main__":
    raise SystemExit(main())
