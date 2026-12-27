"""Programs that work side by side: how every script here starts them.

    from workers import side_by_side
    with side_by_side(8) as pool:           # otherwise as Python's own ProcessPoolExecutor
        for result in pool.map(work, things):
            ...
            enough(pool)                    # only for a search that has what it wants: stops the others

    python arm/workers.py                   names every script that starts them in another way

numpy and scipy start 24 threads each for their sums in every program, on a machine with as many processors. They reserve 1.5 GB of memory, used or not, and
Windows ends programs that ask for memory when it has none left to promise. Workers share the work among themselves already, so each gets one such thread and
reserves 0.03 GB. The script that starts them keeps the threads it has: numpy and scipy look at the setting once, when they are loaded.
"""

from __future__ import annotations

import ast
import os
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
STARTS = {"concurrent.futures": {"ProcessPoolExecutor"}, "concurrent.futures.process": {"ProcessPoolExecutor"}, "multiprocessing": {"Pool", "Process"}, "multiprocessing.pool": {"Pool"}}


def side_by_side(count, **more):
    os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")          # a worker gets what stands here as it starts
    return ProcessPoolExecutor(count, **more)


def enough(pool):
    """For a search that has found what it wants: what the others are still doing is dropped, not waited for."""
    for p in list((pool._processes or {}).values()):
        p.kill()
    pool.shutdown(wait=True, cancel_futures=True)


def starts_its_own(text):
    """The lines in which a script takes one of Python's own ways to start them."""
    lines = set()
    for n in ast.walk(ast.parse(text)):
        if isinstance(n, ast.ImportFrom):
            found = STARTS.get(n.module, set()) & {a.name for a in n.names}
        elif isinstance(n, ast.Import):                         # the whole of it, and under another name perhaps
            found = {"multiprocessing", "concurrent.futures.process"} & {a.name for a in n.names}
        else:
            found = isinstance(n, ast.Attribute) and n.attr == "ProcessPoolExecutor"
        lines |= {n.lineno} if found else set()
    return sorted(lines)


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    listed = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard", "*.py"], cwd=REPO, capture_output=True, text=True, encoding="utf-8", check=True).stdout.splitlines()
    scripts = [f for f in sorted(set(listed)) if (REPO / f).exists() and REPO / f != Path(__file__).resolve()]
    bad = {f: lines for f in scripts if (lines := starts_its_own((REPO / f).read_text(encoding="utf-8")))}
    for f, lines in bad.items():
        print(f"FAIL  {f}, line {', '.join(map(str, lines))}: starts programs side by side without side_by_side() from arm/workers.py")
    print(f"Verdict: {'FAIL' if bad else 'pass'}: {len(bad)} of {len(scripts)} scripts")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
