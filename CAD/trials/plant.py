"""Does each check see the mistake it is there for? One mistake at a time is planted in a copy of the repository, and its check has to say so.

Run:  python CAD/trials/plant.py                 all of CAD/trials/mistakes.toml (some minutes; every core is busy)
      python CAD/trials/plant.py travel stops    only those with one of these words in the check's name or in the mistake

For when a check was changed, not part of check.py. A mistake counts as seen only if the check fails and prints the words given for it, which it does not
print without the mistake. The copies are in out/planted/; the repository itself is never touched. A second run waits until the first is done.
"""

from __future__ import annotations

import os
import queue
import shutil
import subprocess
import sys
import time
import tomllib
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
COPIES = REPO / "out" / "planted"
sys.path[:0] = [str(REPO / "CAD"), str(REPO / "arm")]
from meshes import alone  # noqa: E402

AT_ONCE = 3                         # each check takes several cores itself
LONGEST = 900                       # seconds for one check


@lru_cache
def sources():
    """What the copy is made of: all that git keeps or would keep, but of EYOU's own files only what the simulated joints read."""
    names = subprocess.run(["git", "ls-files", "-co", "--exclude-standard"], cwd=REPO, capture_output=True, text=True, encoding="utf-8", check=True).stdout.splitlines()
    return [n for n in names if (not n.startswith("Hardware/vendor/") or n.endswith(".eds")) and (REPO / n).is_file()]


def fresh(copy):
    """The copy as the repository is now. What the checks make for themselves stays: it is only right for the files it was made from."""
    keep = {copy / name for name in sources()}
    for old in [f for f in copy.rglob("*") if f.is_file() and f not in keep and not {"out", ".meshes", "__pycache__"} & set(f.relative_to(copy).parts)]:
        old.unlink()
    for name in sources():
        new, old = REPO / name, copy / name
        if not old.exists() or old.read_bytes() != new.read_bytes():
            old.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(new, old)
    if not (copy / "CAD" / ".meshes").exists():             # else the simulator's shapes are made once more for each copy
        shutil.copytree(REPO / "CAD" / ".meshes", copy / "CAD" / ".meshes")


def run(copy, *command):
    done = subprocess.run([sys.executable, *command], cwd=copy, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=LONGEST,
                          env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    return done.returncode, done.stdout + done.stderr


def plant(copy, mistake):
    """Makes the change; a sentence if it cannot be made."""
    for change in ([mistake] if "file" in mistake else []) + mistake.get("also", []):
        file = copy / change["file"]
        text = file.read_bytes().decode("utf-8").replace("\r\n", "\n")
        at = text.find(change["after"]) if "after" in change else 0
        at = text.find(change["old"], at) if at >= 0 else at
        if at < 0:
            return f"{change['file']} has no longer what it changes"
        file.write_bytes((text[:at] + change["new"] + text[at + len(change["old"]):]).encode("utf-8"))
    if "shape" in mistake:
        shape = {"name": "planted", "mass": 0.001} | mistake["shape"]            # Python writes these values as TOML does
        with open(copy / "arm" / "bought.toml", "a", encoding="utf-8") as f:
            f.write("\n[[shape]]\n" + "\n".join(f"{k} = {v!r}" for k, v in shape.items()) + "\n")
    if mistake.get("draw"):
        code, text = run(copy, "CAD/trials/trials.py", "draw")
        if code:
            return f"the parts cannot be drawn with it: {text[-300:]}"
    return ""


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    words = sys.argv[1:]
    all_ = tomllib.loads((Path(__file__).parent / "mistakes.toml").read_text(encoding="utf-8"))["mistake"]
    mistakes = [m for m in all_ if not words or any(w in m["check"] or w in m["what"] for w in words)]
    if not mistakes:
        print(f"No mistake with {' or '.join(words)} in it. The checks are: {', '.join(sorted({m['check'] for m in all_}))}")
        return 2
    free = queue.Queue()
    for i in range(AT_ONCE):
        free.put(COPIES / str(i + 1))

    def in_a_copy(do):
        copy = free.get()
        try:
            fresh(copy)
            return do(copy)
        finally:
            free.put(copy)

    def without(check):
        return in_a_copy(lambda copy: run(copy, *check.split())[1])

    def one(mistake):
        def do(copy):
            if cannot := plant(copy, mistake):
                return cannot, 0
            start = time.time()
            code, text = run(copy, *mistake["check"].split())
            if mistake["says"] in before[mistake["check"]].result():
                return "the check says the same without it", time.time() - start
            if code and mistake["says"] in text:
                return "", time.time() - start
            return ("the check fails, but does not say it" if code else "NOT SEEN: the check passes") + f". Its end: ...{text[-400:].strip()}", time.time() - start
        return in_a_copy(do)

    bad = 0
    COPIES.mkdir(parents=True, exist_ok=True)
    with alone(COPIES), ThreadPoolExecutor(AT_ONCE) as pool:
        before = {check: pool.submit(without, check) for check in dict.fromkeys(m["check"] for m in mistakes)}
        for mistake, (wrong, seconds) in zip(mistakes, pool.map(one, mistakes)):
            bad += bool(wrong)
            print(f"{'FAIL' if wrong else 'seen'}  {mistake['check']:<24} {mistake['what']} ({seconds:.0f} s)" + ("\n" + wrong if wrong else "").replace("\n", "\n        "), flush=True)
    print("Verdict:", f"FAIL, {bad} of {len(mistakes)} mistakes are not seen" if bad else f"pass, all {len(mistakes)} mistakes are seen")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
