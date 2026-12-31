"""What the pages say, held against where it comes from: their figures, and the index of the decisions and studies. Why it is done so: docs/developments_plans/ADR-020-one_source_for_documents.

    python behind.py                        names each figure that is not what its source says any more, and whether the index is old
    python behind.py make pages             runs the scripts again that have read something else since, puts new values from the data in, makes the index. Commits nothing
    python arm/noted.py some/study.py       runs a script that a page names for the first time, and keeps what it said in arm/notes

A figure says where it comes from by being a link with a title:

    [33 N·m](../arm/arm.toml "J2 torque_limit_back")        a value in the data: the title leads there, name by name. The figure is written in the unit that the data has
    [126 to 343 N](some/study.py "the most it gets")        what a script prints: each figure has to stand somewhere in what it said when it last ran. The title is for a person

Not looked at: the pages under docs/developments_plans, which show what was known on their day. Each of those begins with these lines, and the index there is made from them:

    - **Asked:** the question, as somebody would look for it
    - **Came out:** the answer
    - **When:** 2026-12-31
    - **Subject:** which table of the index it is in. A page without it is in that of the nearest README above it
"""

from __future__ import annotations

import posixpath
import re
import subprocess
import sys
import tomllib
from functools import lru_cache
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [p for p in (str(REPO / "arm"),) if p not in sys.path]

import noted  # noqa: E402

PLANS, INDEX = "docs/developments_plans/", "docs/developments_plans/README.md"
LINK = re.compile(r'(?<!!)\[([^\[\]]*\d[^\[\]]*)\]\(([^)\s#]+\.(?:toml|py))(?:#[^)\s]*)?\s+"([^"]+)"\)')
FIGURE = re.compile(r"(?<![A-Za-wyz\d_.])[-−]?\d+(?:,\d{3})*(?:\.\d+)?")         # not the 2 of J2, but the 1.6 of x1.6
CODE = re.compile(r"```.*?```|`[^`\n]*`", re.S)
HEAD = [re.compile(rf"^- \*\*{word}:\*\* (.+)$", re.M) for word in ("Asked", "Came out", "When", "Subject")]


def read(name):
    return (REPO / name).read_bytes().decode("utf-8").replace("\r\n", "\n")


@lru_cache
def toml(name):
    return tomllib.loads(read(name))


# ---------------------------------------------------------------- figures

def figures(text):
    return [float(f.replace(",", "").replace("−", "-")) for f in FIGURE.findall(text)]


def stands(figure, among):
    """Whether it is one of these. Written without a sign it may be a negative one: "it falls by 33"."""
    return any(abs(figure - a) < 1e-9 or figure >= 0 and abs(figure + a) < 1e-9 for a in among)


def leads(data, words):
    """What these words lead to: each names a key, or a row by its `name`, or by its place in the list. A name may have several words."""
    if not words:
        yield data
    for k in range(len(words), 0, -1):
        name, rest = " ".join(words[:k]), words[k:]
        if isinstance(data, dict) and name in data:
            yield from leads(data[name], rest)
        if isinstance(data, list) and name.isdigit() and int(name) < len(data):
            yield from leads(data[int(name)], rest)
        for rows in data.values() if isinstance(data, dict) else [data]:
            for row in rows if isinstance(rows, list) else ():
                if isinstance(row, dict) and row.get("name") == name:
                    yield from leads(row, rest)


def values(found):
    if isinstance(found, list):
        return [v for f in found for v in values(f)]
    return figures(found) if isinstance(found, str) else [float(found)] if isinstance(found, (int, float)) and not isinstance(found, bool) else []


def links():
    """Each figure on a live page that says where it comes from: (page, where it stands there, the figure, its source, the title)."""
    for page in sorted(noted.ours().values()):
        if page.endswith(".md") and not page.startswith(PLANS) and (REPO / page).is_file():
            for m in LINK.finditer(CODE.sub(lambda code: " " * len(code[0]), read(page))):
                if figures(m[1]):
                    yield page, m.span(1), m[1], posixpath.normpath(posixpath.join(posixpath.dirname(page), m[2])), m[3]


def differ():
    """Each of them that is not what its source says: (page, where it stands there, the figure, why, the figure as it should be or None where a person has to look)."""
    said = {}
    for note in noted.notes().values():
        said.setdefault(note["run"].split()[0], []).extend(note.get("said", ()))
    for page, where, shown, source, title in links():
        have, new = figures(shown), None
        if not (REPO / source).is_file():
            why = f"{source} is gone"
        elif source.endswith(".py"):
            if gone := [h for h in have if not stands(h, figures("\n".join(said.get(source, ()))))]:
                why = f"{source} says no {' and no '.join(f'{g:.10g}' for g in gone)}, \"{title}\"" if said.get(source) else f"what {source} says is not noted yet: python arm/noted.py {source}"
            else:
                continue
        else:
            now = values(next(leads(toml(source), title.split()), None))
            if now and all(stands(h, now) for h in have):
                continue
            why = f"{', '.join(f'{n:.10g}' for n in now)} now in {source}, {title}" if now else f"{source} has no value \"{title}\""
            if len(now) == len(have):
                each = iter(now)
                new = FIGURE.sub(lambda m: f"{next(each) if m[0][0] in '-−' else abs(next(each)):.10g}", shown)
        yield page, where, shown, why, new


def figures_behind():
    return [f"{page}: \"{shown}\": {why}" for page, _, shown, why, _ in differ()]


def put():
    """The new values from the data into their pages, from the last one on a page to the first, so that each still stands where it was found."""
    for page, (start, end), shown, _, new in sorted(differ(), key=lambda d: d[:2], reverse=True):
        if new:
            text = (REPO / page).read_bytes().decode("utf-8")
            lines = "\r\n" if "\r\n" in text else "\n"
            text = text.replace("\r\n", "\n")
            (REPO / page).write_bytes(f"{text[:start]}{new}{text[end:]}".replace("\n", lines).encode("utf-8"))
            print(f"{page}: has changed, \"{shown}\" is \"{new}\" now. Does the sentence round it still hold?")


def run_again():
    """Every script that a page names and that has read something else since it last ran. Returns how many broke off. What was noted for a page that no longer names its script goes."""
    named, broke = {source for _, _, _, source, _ in links()}, 0
    for stem, note in noted.notes().items():
        if "said" in note and note["run"].split()[0] not in named and not note["wrote"]:
            (noted.NOTES / f"{stem}.json").unlink()
        elif "said" in note and note["run"].split()[0] in named and noted.changed(note):
            print(f"python arm/noted.py {note['run']}", flush=True)
            done = subprocess.run([sys.executable, "arm/noted.py", *note["run"].split()], cwd=REPO, capture_output=True, text=True, encoding="utf-8", errors="replace")
            broke += done.returncode != 0
            print("\n".join((done.stdout + done.stderr).strip().splitlines()[-4:]) if done.returncode else "", end="\n" * (done.returncode != 0))
    return broke


# ---------------------------------------------------------------- the index

def head(page):
    """What its first lines say, in the order of HEAD: "" where they do not."""
    return [m[1].strip() if (m := h.search(read(page).split("\n## ")[0])) else "" for h in HEAD] if (REPO / page).is_file() else [""] * len(HEAD)


def index():
    """Its text, and the pages that do not begin with those lines."""
    rows, lacking = [], []
    for page in sorted(f for f in noted.ours().values() if f.startswith(PLANS) and f.endswith(".md") and f != INDEX and (REPO / f).is_file()):
        at = page.removeprefix(PLANS)
        folder, *rest = at.removesuffix(".md").split("/")
        name = ", ".join([folder[:7], *(r for r in rest if r != "README")])
        asked, came, when, subject = head(page)
        above = [f"{PLANS}{'/'.join([folder, *rest][:k])}/README.md" for k in range(len(rest), 0, -1)]
        subject = subject or next(filter(None, (head(a)[-1] for a in above)), "")
        if not (asked and came and re.fullmatch(r"\d{4}-\d\d-\d\d", when) and subject):
            lacking.append((at, read(page).split("\n")[0].lstrip("# ")))
            continue
        own = lambda m: m[0] if ":" in m[1] else f"]({at}{m[1]}" if m[1][0] == "#" else f"]({posixpath.normpath(posixpath.join(posixpath.dirname(at), m[1]))}"      # its links, from here
        rows.append((subject, when, f"| [{name}]({at}) | " + " | ".join(re.sub(r"\]\(([^)\s]+)", own, t).replace("|", "\\|") for t in (asked, came)) + f" | {when} |"))
    subjects = sorted({s for s, _, _ in rows})
    out = ["# Decisions and studies", "", " · ".join(f"[{s}](#{s.lower().replace(' ', '-')})" for s in subjects), "", "In each the newest first: what was asked, what came out, when. A page here shows what was known on its day; what holds today is on the pages that the [README](../../README.md) names.",
           "", "Made by `python behind.py make pages` from the first lines of each page."]
    for subject in subjects:
        out += ["", f"## {subject}", "", "| Page | Asked | Came out | When |", "|---|---|---|---|", *(r for s, _, r in sorted(rows, key=lambda r: r[1], reverse=True) if s == subject)]
    if lacking:
        out += ["", "## Not in the table", "", "These do not say at their head what was asked, what came out, when, or of which subject they are.", "", *(f"- [{title}]({at})" for at, title in lacking)]
    return "\n".join(out) + "\n", [at for at, _ in lacking]


def index_behind():
    text, lacking = index()
    out = [] if (REPO / INDEX).is_file() and read(INDEX) == text else [f"{INDEX} is not what the pages say at their heads: python arm/pages.py"]
    return out + ([f"{len(lacking)} pages do not say at their head what was asked, what came out, when, or of which subject they are. The index names them at its end"] if lacking else [])


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    broke = run_again()
    put()
    (REPO / INDEX).write_text(index()[0], encoding="utf-8", newline="\n")
    return int(broke > 0)


if __name__ == "__main__":
    raise SystemExit(main())
