"""What follows from a part, a board or a cable: all that is made from it, asked before it is changed.

    python behind.py "wrist bracket 2"          also "t-board" or "tap to J1", by the name that everybody uses. A quarter of a minute

Nothing here is a list kept by hand. For what an area marks (CAD/stamp.py, CAD/sheet.py, sim/shapes_check.py), the thing's file is changed in this program's memory only, and whatever then has another
mark follows. The assembly manual says which steps place a thing and which pictures show it, the laid cables which of them lie against it, arm/noted.py which scripts have read its file.
Why it is done so: docs/developments_plans/ADR-010-what_follows_from_what.
"""

from __future__ import annotations

import contextlib
import difflib
import io
import json
import re
import sys
import tomllib
from collections import namedtuple
from concurrent.futures import wait
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [p for p in (str(REPO / "arm"),) if p not in sys.path]

from workers import side_by_side  # noqa: E402

# name: as everybody calls it. file: its STEP file in the repo, None for a cable. stands: what it is called where it stands on the arm, as often as it stands there
Thing = namedtuple("Thing", "name kind file stands")
# how: one of HOW. area: whose it is. what: the thing that follows. by: what makes it follow
Follows = namedtuple("Follows", "how area what by")
HOW = {"command": "BY A COMMAND", "fusion": "IN FUSION, one session at a time (AGENTS.md)", "look": "BY A PERSON OR AN AGENT WHO LOOKS",
       "all": "PICTURES THAT MAY NOT SHOW IT, named only because their script reads the whole arm, or the file with every bought part. The command makes them again and keeps the old one where nothing can be seen",
       "unknown": "PICTURES THAT NO SCRIPT HAS NOTED. Whether it can be seen in them, only a look tells"}
MECHANICAL, MAKING, ELECTRONICS, SOFTWARE = "mechanical design", "making and assembly", "electronics", "software"
KEPT = REPO / "out" / "software" / "follows.json"
SOON = 30.0                     # s: what is answered by then is shown at once
WAYS = "arm/bought.toml"        # the cables' drawn ways are in it, among the bought parts
NEAR = 0.5                      # mm: so much nearer another thing may be than this one, and a cable still lies against this one as well


def plain(name):
    return re.sub(r"[^a-z0-9]+", "", name.lower())


def toml(path):
    return tomllib.loads((REPO / path).read_text(encoding="utf-8"))


def everything():
    """Every part, board and cable of ours: [Thing]."""
    arm, bought = toml("arm/arm.toml"), toml("arm/bought.toml")["shape"]
    ours = arm["part"] + arm["tool_part"] + toml("CAD/skin/pieces.toml")["piece"]
    on = lambda key, name: [s["name"] for s in bought if s.get(key) == name and "*" not in s["name"]]
    out = [Thing(p["name"], "part", REPO / "CAD" / f"{p['step']}.step", on("printed", p["name"]) or [q["name"] for q in ours if q["step"] == p["step"]]) for p in ours]
    out += [Thing(f.stem, "board", f, on("board", f.stem) or [f.stem]) for f in sorted((REPO / "Hardware" / "boards").glob("*/*.step")) if f.stem == f.parent.name]
    return out + [Thing(c["name"], "cable", None, [c["name"]]) for c in toml("arm/cables.toml")["cable"]]


def find(asked):
    """The thing of that name, or the names that come near."""
    all_, key = everything(), plain(Path(asked).stem if asked.endswith((".step", ".kicad_pcb")) else asked)
    for names in (lambda t: [t.name], lambda t: [t.file.stem] if t.file else [], lambda t: t.stands):
        if found := next((t for t in all_ if key in map(plain, names(t))), None):
            return found, []
    names = {plain(n): n for t in all_ for n in (t.name, *t.stands)}
    near = [n for k, n in names.items() if key in k or all(w in n.lower() for w in asked.lower().split())]
    return None, near[:8] or [names[k] for k in difflib.get_close_matches(key, names, 8, 0.5)]


def called(t):
    """All its names, also where it stands on the bench as a piece of a tool's holder."""
    import tool_change
    return {t.name, *t.stands, *(f"holder of the {tool}, {what}" for tool in tool_change.HOLDERS["at"] for what, part, _ in tool_change.holder_parts(tool)[0] if part == t.name)}


@contextlib.contextmanager
def changed(file):
    """As if this file were another one: for this program, and only as long as this lasts. The file itself is not touched."""
    reads = Path.read_bytes
    Path.read_bytes = lambda self: reads(self) + (b" " if self.name == file.name and self.resolve() == file else b"")
    try:
        yield
    finally:
        Path.read_bytes = reads


def some(names, most=6):
    names = list(dict.fromkeys(names))
    return "; ".join(names[:most]) + (f" and {len(names) - most} more" if len(names) > most else "")


# ---------------------------------------------------------------- each area's answer: [Follows]

def marked(t):
    """What the areas mark by the thing's file: STEP files, pages for the shop, the lock's shapes in the simulator."""
    if not t.file:
        there = len(list((REPO / "CAD" / "bought").glob("*.step")))      # they share one mark, and it holds the whole file of the ways (CAD/stamp.py)
        return [Follows("command", MECHANICAL, f"if its drawn way changes: the STEP files of all screws, boards and bought parts, {there} files written together", "python CAD/bought/write_steps.py")]
    import cam
    import shapes_check
    import sheet
    import stamp
    steps = [p.relative_to(stamp.CAD).as_posix() for p in sorted(stamp.CAD.glob("*/*.step"))]
    marks = lambda: ({s: stamp.sources(s) for s in steps}, {n: sheet.source(n) for n in sheet.described()}, shapes_check._marks())
    was = marks()
    with changed(t.file):
        now = marks()
    steps, pages, shapes = ([k for k in a if a[k] != b[k]] for a, b in zip(was, now))
    file, out = t.file.relative_to(REPO).as_posix(), []
    if t.kind == "board":
        if t.name in toml("Firmware/pins.toml") or (REPO / "Firmware" / t.name).is_dir():
            out.append(Follows("look", SOFTWARE, "its firmware, if a pin of a processor gets another job", "python Firmware/pins.py"))
        out.append(Follows("command", ELECTRONICS, f"its STEP file, {file}", f"python Hardware/boards/check.py {t.name} write"))
    else:
        out.append(Follows("command", MECHANICAL, f"its STEP file, {file}", "python CAD/gripper/try_gripper.py write" if "/gripper/" in file else "python CAD/trials/trials.py draw"))
    if bought := [s for s in steps if s.startswith("bought/")]:
        out.append(Follows("command", MECHANICAL, f"the STEP files of all screws, boards and bought parts, {len(bought)} files written together", "python CAD/bought/write_steps.py"))
    out += [Follows("command", MECHANICAL, f"the STEP file CAD/{s}", "python CAD/trials/trials.py draw") for s in steps if not s.startswith("bought/")]
    if shapes:
        out.append(Follows("command", SOFTWARE, "its shape where the simulator changes tools, held against the drawn one", "python sim/shapes_check.py"))
    for name in pages:
        how, _ = sheet.described()[name]
        if how == "clampings":
            out.append(Follows("fusion", MAKING, f"the tool paths of {name}, {len(toml('CAD/clampings.toml')[cam.slug(name)]['clamping'])} clampings",
                               f'python CAD/cam.py plan "{name}", CAD/cam_fusion.py in Fusion, python CAD/cam.py check "{name}"'))
        elif how == "printing":
            out.append(Follows("fusion", MAKING, f"the verdict on the print of {name}", 'CAD/cam_fusion.py in Fusion, "print"'))
        out.append(Follows("command" if how == "turning" else "fusion", MAKING, f"{'its' if name == t.name else f'the'} page for the shop, docs/making-sheets/{cam.slug(name)}.md" + ("" if how == "turning" else ", after that"),
                           f'python CAD/sheet.py "{name}"'))
    import drawing
    if (slug := cam.slug(t.name)) in drawing.jobs():
        out.append(Follows("command", MAKING, f"its shop drawing, docs/drawings/{t.file.stem}.pdf. A second reader goes over it anew", f'python CAD/drawing.py "{drawing.jobs()[slug]["name"]}"'))
    return out


def model(t):
    """In which files of the arm's model in Fusion it stands."""
    import stamp
    import write_model
    if t.kind == "cable":
        import draw
        there = [f"cables, {n.replace('-', ' ')}" for n, wires in draw.files().items() if t.name in {w[0] for w in wires}]
    else:
        there = [f for f, parts in write_model.files().items() if f != write_model.HOLDER and {n for n, *_ in parts} & called(t)]
        there += [n for n, (f, _) in stamp.in_the_model().items() if not n.startswith("cables") and any(f"'{s}'" in f.read_text(encoding="utf-8", errors="replace") for s in called(t))]
        there += [write_model.HOLDER] if called(t) - {t.name, *t.stands} else []
    out = [Follows("command", ELECTRONICS, f"the STEP files of the cables that hold it: {', '.join(there)}", "python Hardware/cables/draw.py")] if there and t.kind == "cable" else []
    return out + ([Follows("fusion", MECHANICAL, f"the arm's model, its file{'s' * (len(there) > 1)} \"{'", "'.join(there)}\"", "python CAD/assembly/write_model.py, then CAD/bought/bought_fusion.py in Fusion")] if there else [])


def manual_says():
    """The assembly manual's steps, by name only: what each adds, shows and connects. The names change with the data and not with a size, so they are kept in out/ until one of those files changes: to ask
    the manual itself takes two minutes."""
    import noted
    of = {f: noted.mark(f) for f in sorted(noted.ours().values()) if f != "CAD/dims.py" and re.fullmatch(r"(arm|CAD|CAD/skin|CAD/gripper|sim/apps)/[\w-]+\.(toml|py)", f)}
    if KEPT.is_file() and (kept := json.loads(KEPT.read_text(encoding="utf-8")))["of"] == of:
        return kept["steps"]
    import manual
    steps = [dict(number=r["number"], page=r["page"], adds=[*r["adds"]], shows=[*r["old"], *r["new"]] if "see" in r["step"] else [], picture="see" in r["step"], cables=[n for x in r["lines"] for n in x["names"]])
             for r in manual.records()]
    KEPT.parent.mkdir(parents=True, exist_ok=True)
    KEPT.write_text(json.dumps(dict(of=of, steps=steps)), encoding="utf-8")
    return steps


def assembled(t):
    """The steps and pictures of the assembly manual."""
    names, steps, stem = called(t), manual_says(), t.file.stem if t.file else None
    its = lambda n: n in names or plain(n) == plain(t.name) or n.startswith(tuple(f"{s}, " for s in names))
    placed = [s for s in steps if (t.name in s["cables"] if t.kind == "cable" else any(map(its, s["adds"])))]
    shown = [s for s in (placed if t.kind == "cable" else steps) if s["picture"] and (t.kind == "cable" or any(map(its, s["shows"])))]
    own = [f.name for f in sorted((REPO / "docs" / "manual").glob("*.png")) if stem and stem in f.stem and not re.match(r"\d+-", f.name)]
    said = [f"step{'s' * (len(placed) > 1)} {', '.join(str(s['number']) for s in placed)} (\"{'", "'.join(dict.fromkeys(s['page'] for s in placed))}\")"] if placed else []
    said += [f"{len(shown)} of its {sum(s['picture'] for s in steps)} pictures"] if shown else []
    return [Follows("command", MAKING, f"the assembly manual: {'; '.join(said + own)}", "python CAD/manual.py page, not now but once before a push")] if said or own else []


def cabled(t):
    """The laid cables that end on it or lie against it."""
    laid, text = json.loads((REPO / "Hardware" / "cables" / "laid.json").read_text(encoding="utf-8")), toml("arm/cables.toml")
    if t.kind == "cable":
        return [Follows("look", ELECTRONICS, "the way it is laid, and with it the length to cut and what lies beside it", "python Hardware/cables/lay.py")] if t.name in laid else []
    import solids
    out, ends = [], [c["name"] for c in text["cable"] if any(text["thing"].get(e, {}).get("board") == t.name for e in c["ends"])]
    if ends:
        out.append(Follows("look", ELECTRONICS, f"{len(ends)} cables that end on it, if a plug moves or a pin changes: {some(ends, 99)}", "arm/cables.toml, then python arm/cables.py"))
    there = [s for n, s in solids.parts().items() if n in t.stands] + ([solids.step(t.file)] if t.name.startswith("skin, ") else [])
    there += list({s["board"][1:][0].tobytes(): solids.own_board(s) for s in solids.bought_items.shapes(("boards", "wired camera")) if s["name"] in t.stands and "board" in s}.values())
    if beside := against(there, laid):
        out.append(Follows("look", ELECTRONICS, f"{len(beside)} laid cables that lie against it, if it changes there: {some(beside, 99)}", "python Hardware/cables/check.py says which, python Hardware/cables/lay.py lays them again"))
    return out


def against(there, laid):
    """The laid cables that have nothing nearer beside them than these solids, somewhere on their way."""
    import lay
    import numpy as np
    out, ways = [], [(n, np.array(w["way"], float), np.array(w["beside"], float)) for n, c in laid.items() for w in c["wires"]]
    x, beside = np.vstack([w for _, w, _ in ways]), np.concatenate([b for *_, b in ways])
    whose, off = np.repeat([n for n, *_ in ways], [len(w) for _, w, _ in ways]), np.full(len(x), np.inf)
    for solid in there:
        corners, three = lay.mesh(solid, 0.08)
        if len(three) and (k := np.flatnonzero(((x > corners.min(0) - lay.FAR) & (x < corners.max(0) + lay.FAR)).all(1))).size:
            off[k] = np.minimum(off[k], np.abs(lay.distance(corners, three, x[k])))
    near = (off < lay.FAR - NEAR) & (off <= np.maximum(beside, 0.0) + NEAR)
    return [n for n in laid if (near & (whose == n)).any()]


def seen(t):
    """The pictures on the pages, by the notes of the scripts that drew them; and the pages that name it."""
    import noted
    out, parts = [], [f for f in noted.ours().values() if f.endswith(".step") and f.startswith(("CAD/", "Hardware/boards/"))]
    file = t.file.relative_to(REPO).as_posix() if t.file else WAYS
    for note in noted.notes().values():
        if file in note["read"]:
            whole = not t.file or sum(f in note["read"] for f in parts) > len(parts) / 2
            area = noted.AREAS.get(note["run"].split("/")[0], MECHANICAL)
            out.append(Follows("all" if whole else "command", area, some([f.removeprefix("docs/pictures/") for f in note["wrote"]], 3), noted.again(note)))
    out.append(Follows("all", SOFTWARE, "every film, in Fusion", "film/README.md"))
    for o in noted.others():
        if o["how"] == "without a script in the repo" or o["how"] == "drawn by hand" and t.kind != "part":
            out.append(Follows("unknown", "arm/notes/others.toml", f"{', '.join(o['files'])}, {o['how']}", "look at them"))
    words = {t.name} if t.kind != "board" else {*t.stands, *((t.name, t.name.replace("-", " ")) if "-" in t.name else ())}      # "control" alone is a word of many pages
    pages = [f for f in sorted(noted.ours().values()) if f.endswith(".md") and not f.startswith(("docs/manual/", "docs/making-sheets/", "docs/developments_plans/", ".claude/", "docs/todo.md"))
             and any(re.search(rf"(?<![\w-]){re.escape(w)}(?![\w-])", (REPO / f).read_text(encoding="utf-8"), re.I) for w in words)]
    if pages:
        out.append(Follows("look", "each page's area", f"{len(pages)} pages that name it: {some(pages, 8)}", "read them again"))
    return out


# ---------------------------------------------------------------- the question

ASKED = marked, model, cabled, seen, assembled


def answer(k, t):
    sys.path[:0] = [str(REPO / p) for p in ("sim", "sim/apps", "Software", "CAD", "CAD/assembly", "CAD/trials", "CAD/bought", "CAD/skin", "arm")] + ([str(REPO / "Hardware" / "cables")] if ASKED[k] in (model, cabled) else [])
    try:
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            return ASKED[k](t), None
    except BaseException as why:
        return [], f"{ASKED[k].__doc__.splitlines()[0]} CANNOT TELL: {type(why).__name__}: {why}"


def source(t):
    """Where it is changed."""
    if t.kind == "cable":
        return f"its ends and wires in arm/cables.toml, its drawn way in {WAYS}"
    if t.kind == "board":
        return f"set in Hardware/boards/{t.name}"
    script = t.file.parent / f"{t.file.parent.name}_fusion.py"
    return f"its sizes in CAD/dims.py, drawn by {script.relative_to(REPO).as_posix()}" if script.is_file() else "its sizes in CAD/dims.py"


def tell(asked) -> int:
    t, near = find(asked)
    if not t:
        print(f"No part, board or cable of ours is called \"{asked}\"." + (f" Did you mean: {'; '.join(near)}?" if near else " Their names: arm/arm.toml, CAD/skin/pieces.toml, Hardware/boards, arm/cables.toml"))
        return 2
    print(f"{t.name}: a {t.kind} of this arm, {source(t)}" + (f". On the arm: {some(own)}" if (own := [n for n in t.stands if not any(n.startswith(f"{o}, ") for o in t.stands)]) != [t.name] else ""))
    print("When it changes, all this is made from it and has to follow. Whether the change fits, python check.py says afterwards:", flush=True)
    failed = []
    with side_by_side(len(ASKED), max_tasks_per_child=1) as pool:
        asked_ = [pool.submit(answer, k, t) for k in range(len(ASKED))]
        done = wait(asked_, timeout=SOON).done
        soon = [a for a in asked_ if a in done]
        failed += show(a.result() for a in soon)
        if late := [a for a in asked_ if a not in soon]:
            print("\nStill to come, as the arm's data has changed since this was last asked: the assembly manual. A minute or two ...", flush=True)
            failed += show(a.result() for a in late)
    print("\n" + ("\n".join(failed) if failed else "Nothing to do for the simulator: it takes the new shape by itself the next time it is run.\nAfterwards python behind.py says what has not followed yet."))
    return 1 if failed else 0


def show(answers):
    """Prints what follows, by how it follows. Returns what could not be told."""
    answers = list(answers)
    for how, words in HOW.items():
        if mine := [f for found, _ in answers for f in found if f.how == how]:
            print(f"\n{words}")
            for f in mine:
                print(f"  {f.by}: {f.what}" if how == "all" else f"  {f.what}\n      {f.by}  [{f.area}]", flush=True)
    return [why for _, why in answers if why]
