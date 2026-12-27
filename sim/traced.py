"""Runs a check in a process of its own and says how that ended, when it did not end well.

A check loads the firmware as a library. A slip in it, which on the chip would halt the processor, ends the whole process at once and without a word. So Python's own
fault handler is on, which prints where every program stood, and the exit code is printed by a process that has no firmware in it.

    if __name__ == "__main__":
        traced.run(main)
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "arm"))
from workers import starts  # noqa: E402

INSIDE = "CHECK_IS_TRACED"


def run(main):
    if os.environ.get(INSIDE):
        raise SystemExit(main())
    code = subprocess.run([sys.executable, *sys.argv], env=starts({**os.environ, INSIDE: "1", "PYTHONFAULTHANDLER": "1"})).returncode & 0xFFFFFFFF
    if code:
        print(f"{os.path.basename(sys.argv[0])} ended with exit code {code}" + (f" (0x{code:08X})" if code > 255 else ""), flush=True)
    raise SystemExit(1 if code else 0)
