"""Programs that work side by side: how every script here starts them.

    from workers import side_by_side
    with side_by_side(8) as pool:           # otherwise as Python's own ProcessPoolExecutor
        for result in pool.map(work, things):
            ...
            enough(pool)                    # only for a search that has what it wants: stops the others

    subprocess.run(..., env=starts({**os.environ}))     for whoever has to start one by another way

    python arm/workers.py                   names every script that starts them in another way, and looks whether a program that is started so, or by check.py, asks Windows still

numpy and scipy start 24 threads each for their sums in every program, on a machine with as many processors. They reserve 1.5 GB of memory, used or not, and
Windows ends programs that ask for memory when it has none left to promise. Workers share the work among themselves already, so each gets one such thread and
reserves 0.03 GB. The script that starts them keeps the threads it has: numpy and scipy look at the setting once, when they are loaded.

Nor does a worker ask Windows' WMI service what machine this is. Python does that by itself as numpy, scipy or mujoco are loaded, and on a full machine it ended some of them without a word.
What stops it is a file that Python looks for as it starts, arm/start/sitecustomize.py, which also says how such a program dies. A script that is started by hand, and not by check.py, still asks
once itself; those in sim/ that run through traced.py do not.

A worker that dies says where it stood, by Python's own fault handler, and side_by_side() says how it ended: some ends pass that handler by. Python itself says only that a process "was terminated abruptly".
"""

from __future__ import annotations

import ast
import faulthandler
import multiprocessing
import os
import platform
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
START = REPO / "arm" / "start"
STARTS = {"concurrent.futures": {"ProcessPoolExecutor"}, "concurrent.futures.process": {"ProcessPoolExecutor"}, "multiprocessing": {"Pool", "Process"}, "multiprocessing.pool": {"Pool"}}


def starts(env):
    """This environment, and with it what keeps a program from asking, and lets it say where it stood if it dies."""
    env.setdefault("PYTHONFAULTHANDLER", "1")
    path = env.get("PYTHONPATH", "").split(os.pathsep)
    if str(START) not in path:
        env["PYTHONPATH"] = os.pathsep.join([str(START), *filter(None, path)])
    return env


def asks(_=None):
    """Whether Python would ask Windows' WMI service in this program."""
    return getattr(platform, "_wmi_query", asks).__module__ == "platform"


class Worker(multiprocessing.get_context("spawn").Process):
    dropped = False

    def terminate(self):                                        # when one of them is gone, Python calls this for all
        if self.exitcode is None:
            super().terminate()
        elif self.exitcode and not self.dropped:
            print(f"a program that worked beside others is gone: exit code 0x{self.exitcode & 0xFFFFFFFF:08X}. Where it stood is said above, if Python saw it", file=sys.stderr, flush=True)
        self.dropped = True                                     # it calls twice


class Side(type(multiprocessing.get_context("spawn"))):
    Process = Worker


def silent(_=None):
    """Whether this program would die without a word."""
    return not faulthandler.is_enabled()


def side_by_side(count, **more):
    os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")          # a worker gets what stands here as it starts
    starts(os.environ)
    return ProcessPoolExecutor(count, **{"mp_context": Side(), **more})


def enough(pool):
    """For a search that has found what it wants: what the others are still doing is dropped, not waited for."""
    for p in list((pool._processes or {}).values()):
        p.dropped = True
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
    sys.path.insert(0, str(REPO))
    listed = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard", "*.py"], cwd=REPO, capture_output=True, text=True, encoding="utf-8", check=True).stdout.splitlines()
    scripts = [f for f in sorted(set(listed)) if (REPO / f).exists() and REPO / f != Path(__file__).resolve()]
    bad = {f: lines for f in scripts if (lines := starts_its_own((REPO / f).read_text(encoding="utf-8")))}
    for f, lines in bad.items():
        print(f"FAIL  {f}, line {', '.join(map(str, lines))}: starts programs side by side without side_by_side() from arm/workers.py")
    from check import ENVIRONMENT                               # at the root
    worker, check = "a worker of side_by_side()", "a check that check.py starts"
    with side_by_side(1) as pool:
        still = [name for name, does in ((worker, pool.submit(asks).result()), (check, str(START) not in ENVIRONMENT.get("PYTHONPATH", "").split(os.pathsep))) if does]
        mute = [name for name, does in ((worker, pool.submit(silent).result()), (check, not ENVIRONMENT.get("PYTHONFAULTHANDLER"))) if does]
    for name in still:
        print(f"FAIL  {name} still asks Windows what machine this is, of which programs die on a full machine: arm/start/sitecustomize.py does not reach it")
    for name in mute:
        print(f"FAIL  {name} would die without saying where it stood: starts() does not reach it")
    still += mute
    print(f"Verdict: {'FAIL' if bad or still else 'pass'}: {len(bad)} of {len(scripts)} scripts start programs their own way{'' if still else ', and none that is started asks Windows what machine this is or dies without a word'}")
    return 1 if bad or still else 0


if __name__ == "__main__":
    raise SystemExit(main())
