"""Who is behind: does what each area made still belong to the arm as it is drawn now?

Run:  python behind.py
      python behind.py "wrist bracket 2"        before a part, a board or a cable is changed: all that is made from it, each with its command (arm/follows.py)
      python behind.py make mechanical          after it: makes again what is behind of one area's things, of the `pages`' figures, or of `all`, as far as that needs neither Fusion nor a look. Then it says what is left

`make` commits nothing. A picture that looks the same stays as it is; one that does not is laid beside its old one in out/noted, for a look.

One line for each thing that is made from the arm, by area, and for what the pages say of it (arm/pages.py), and under it what has not followed and the command that makes it follow. It checks nothing by itself:
each answer is that area's own check, asked only whether it is out of date. That something is up to date does not say that it is right: that is check.py's question.
"Cannot tell" counts as behind: an answer that broke off. It takes some seconds; the first time after a part has changed some answers take two to four minutes, and come last.
"""

from __future__ import annotations

import contextlib
import io
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor, wait
from functools import partial
from pathlib import Path

REPO = Path(__file__).resolve().parent
sys.path.insert(0, str(REPO / "arm"))

from workers import side_by_side, starts  # noqa: E402


def together(lines):
    """[(what, why)] as few lines: whatever has the same reason stands in one, the first four by name."""
    by = {}
    for what, why in lines:
        by.setdefault(why.removeprefix("is "), []).append(what)
    return [f"{', '.join(names[:4])}{f' and {len(names) - 4} more' if len(names) > 4 else ''}: {why}" for why, names in by.items()]


def drawn():
    import stamp
    return together(line.split(" ", 1) for line in stamp.stale())


def paths():
    import tomllib
    import cam
    out = []
    for part in tomllib.loads((REPO / "CAD" / "clampings.toml").read_text(encoding="utf-8")).values():
        try:
            cam.current(part["name"])
        except cam.NotNow as no:
            out.append((part["name"], f"{no}: python CAD/cam.py plan, then the paths in Fusion (docs/making.md)"))
    return together(out)


def pages():
    import manual
    return manual.behind()


def sheets():
    import sheet
    return sheet.behind()


def drawings():
    import drawing
    return drawing.behind()


def older_sheets():
    import cam
    import sheet
    known = {cam.slug(n): n for n in sheet.described()}
    return [known[slug] for slug, p in sheet.made().items() if slug in known and p["of"] != sheet.source(known[slug])]


def pictures(area, fusion=False):
    import noted
    return noted.behind(area, fusion)


def laid():
    import check
    return check.behind()


def shapes():
    import shapes_check
    return shapes_check.behind()


def figures():
    import pages
    return pages.figures_behind()


def index():
    import pages
    return pages.index_behind()


def touches():
    import plate_touches
    return plate_touches.behind()


def measures():
    import measure_touches
    return measure_touches.behind()


def chips():
    sys.path.insert(0, str(REPO / "Firmware"))
    import build
    return build.behind()


# whose, what, the question, and what `make` may run for it, or why it may not
ROWS = [("mechanical design", "the STEP files, from the sizes and scripts", drawn, ("CAD/trials/trials.py", "CAD/gripper/try_gripper.py")),
        ("mechanical design", "the pages' pictures that a script draws", partial(pictures, "mechanical design"), ("arm/noted.py",)),
        ("making and assembly", "the tool paths", paths, "only in Fusion"),
        ("making and assembly", "the assembly manual", pages, "python CAD/manual.py page, once before a push"),
        ("making and assembly", "the pages on how each part is made", sheets, ("CAD/sheet.py",)),
        ("making and assembly", "the shop drawings", drawings, ("CAD/drawing.py",)),
        ("electronics", "the cables as they lie", laid, ("Hardware/cables/draw.py",)),
        ("software", "what touches in a tool change, in the simulator", shapes, ("sim/shapes_check.py",)),
        ("software", "where the touch probe touches the base plate", touches, ("sim/apps/plate_touches.py",)),
        ("software", "where it touches the bench to measure the arm", measures, ("sim/apps/measure_touches.py",)),
        ("software", "the programs for our boards' own chip", chips, ("Firmware/build.py",)),
        ("software", "the pages' pictures that a script draws", partial(pictures, "software"), ("arm/noted.py",)),
        ("software", "the pictures of the tool change, simulated and drawn in Fusion", partial(pictures, "software", True), "some minutes, once before a push"),
        ("pages", "the figures that are links to where they come from, a script's as it last ran", figures, ("arm/pages.py",)),
        ("pages", "the index of the decisions and studies", index, ("arm/pages.py",))]
ORDER = drawn, laid, shapes, sheets             # what comes first; pictures last, as they show the rest

SOON = 15.0             # s: what is answered by then is shown at once


def asked(k):
    """(whether it could be told, what is behind). Each in a process of its own, as two areas may call a file by the same name."""
    sys.path[:0] = [str(REPO / p) for p in ("Hardware/cables", "sim", "sim/apps", "Software", "CAD", "CAD/assembly", "CAD/trials", "arm")]
    try:
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            return True, list(ROWS[k][2]())
    except BaseException as why:                    # a check that stops itself says why as it ends
        return False, [f"{why}" if isinstance(why, SystemExit) else f"{type(why).__name__}: {why}"]


def latest():
    """The last change of what the arm is made of, and how many of those files are being worked on."""
    git = lambda *a: subprocess.run(["git", *a, "--", "arm", "CAD", "Hardware"], cwd=REPO, capture_output=True, text=True, encoding="utf-8").stdout.strip()
    said, open_ = git("log", "-1", "--format=%ad, %s", "--date=format:%d %B %H:%M"), len(git("status", "--short").splitlines())
    said = said if len(said) < 130 else said[:127].rsplit(" ", 1)[0] + " ..."
    return f"The arm last changed on {said}" + (f"\n{open_} of its files are being worked on and are looked at as they are now" if open_ else "")


def say(answers):
    """The rows that are answered, by area. Says which areas are behind."""
    area, behind = "", []
    for k, answer in sorted(answers.items()):
        (of, what, _, how), (told, lines) = ROWS[k], answer.result()
        if of != area:
            print(f"\n{of}")
            area = of
        print(f"  {'up to date' if told and not lines else 'BEHIND' if told else 'CANNOT TELL':<13}{what}{f' ({how})' if lines and isinstance(how, str) else ''}", flush=True)
        for line in lines:
            print(f"{'':15}{line}", flush=True)
        behind += [of] if lines or not told else []
    return behind


def alone(question, *words):
    """One question in a program of its own, which reads every file anew."""
    with side_by_side(1, max_tasks_per_child=1) as pool:
        return pool.submit(question, *words).result()


def commands(k):
    """What may be run by itself for a row that is behind: [the words of a command]."""
    _, _, question, may = ROWS[k]
    if question is sheets:
        names = alone(named)
        return [["CAD/sheet.py", *names]] if names else []
    if question is figures:                     # always: which scripts have to run again is not named above
        return [["arm/pages.py"]]
    _, lines = alone(asked, k)
    found = [m[1].split() for line in lines if (m := re.search(r"(?:python|run) ((?:arm|CAD|Hardware|Firmware|sim)/\S+\.py.*)$", line))]
    return [list(c) for c in dict.fromkeys(map(tuple, found)) if c[0] in may]


def named():
    sys.path[:0] = [str(REPO / p) for p in ("CAD", "arm")]
    return older_sheets()


def ran(words):
    done = subprocess.run([sys.executable, *words], cwd=REPO, env=starts({**os.environ, "PYTHONUTF8": "1"}), capture_output=True, text=True, encoding="utf-8", errors="replace")
    return words, done.returncode, (done.stdout + done.stderr).strip().splitlines()


def make(whose) -> int:
    areas = [a for a in dict.fromkeys(of for of, *_ in ROWS) if whose == "all" or whose and a.startswith(whose)]
    if not areas:
        print("Whose things? python behind.py make mechanical, making, electronics, software or pages, or all")
        return 2
    bad, look, open_ = 0, [], []
    rows = sorted((k for k, (of, _, _, may) in enumerate(ROWS) if of in areas and not isinstance(may, str)), key=lambda k: ORDER.index(q) if (q := ROWS[k][2]) in ORDER else len(ORDER))
    for k in rows:
        for _ in range(3):                      # one thing made anew may leave the next of its kind behind: the screws follow the drawn parts
            if not (todo := commands(k)):
                break
            print(f"\n{ROWS[k][0]}: {ROWS[k][1]}", flush=True)
            with ThreadPoolExecutor(4 if len(todo) > 4 else 1) as pool:
                for words, code, said in pool.map(ran, todo):
                    print(f"  {'not done' if code else 'done':<10}python {' '.join(f'\"{w}\"' if ' ' in w else w for w in words)}", flush=True)
                    look += [s for s in said if ": has changed" in s]
                    open_ += [s.partition(": ")[2].partition(". In git")[0] for s in said if "not committed" in s]
                    print("".join(f"{'':12}{s}\n" for s in said[-6:] * bool(code)), end="")
                    bad += bool(code)
            if ROWS[k][2] is not drawn:
                break
    if look:
        print("\nThese are different now. Whether each is still good, only a look tells:\n  " + "\n  ".join(look))
    if open_:
        print(f"\nMade from files that are not committed yet: {'; '.join(dict.fromkeys(open_))}. What was made belongs into the same commit, or into one after it")
    print("\nWhat is left:")
    return max(who(), bool(bad))


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    if sys.argv[1:]:
        if sys.argv[1] == "make":
            return make(" ".join(sys.argv[2:]))
        import follows
        return follows.tell(" ".join(sys.argv[1:]))
    return who()


def who() -> int:
    print(latest(), flush=True)
    with side_by_side(len(ROWS), max_tasks_per_child=1) as pool:
        answers = {k: pool.submit(asked, k) for k in range(len(ROWS))}
        wait(answers.values(), timeout=SOON)
        now = {k: a for k, a in answers.items() if a.done()}
        behind = say(now)
        if later := {k: a for k, a in answers.items() if k not in now}:
            print(f"\nStill being looked at: {', '.join(ROWS[k][1] for k in later)} ...", flush=True)
            behind += say(later)
    behind = [of for of in dict.fromkeys(of for of, *_ in ROWS) if of in behind]
    print(f"\nBehind: {', '.join(behind)}" if behind else "\nNobody is behind")
    return 1 if behind else 0


if __name__ == "__main__":
    raise SystemExit(main())
