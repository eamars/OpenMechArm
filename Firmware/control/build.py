"""Builds the control board's firmware for the PC, as a library that the simulator loads (sim/control_board.py).

Run:  python Firmware/control/build.py        only what has changed is built again; it goes to out/software/control

The compiler is the Python package ziglang. The chip's layer, for the RP2350, comes beside pc/.
"""

from __future__ import annotations

import hashlib
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "out" / "software" / "control"
sys.path.insert(0, str(HERE))

import describe  # noqa: E402

ENDING = {"win32": ".dll", "darwin": ".dylib"}.get(sys.platform, ".so")
FLAGS = ["-std=c11", "-Wl,--export-all-symbols", "-O2", "-Wall", "-Wextra", "-Werror", "-fsanitize=undefined", "-fsanitize-trap=undefined"]      # a slip in the arithmetic ends the run


def pc() -> Path:
    """The library, built if the sources or the arm have changed since."""
    sources = sorted([*HERE.glob("core/*.[ch]"), *HERE.glob("pc/*.[ch]")])
    described = describe.header()
    mark = hashlib.sha256(described.encode() + b"".join(s.read_bytes() for s in sources) + " ".join(FLAGS).encode()).hexdigest()[:12]
    library = OUT / f"control-{mark}{ENDING}"
    if not library.exists():
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT / "described.h").write_text(described, encoding="utf-8")
        fresh = OUT / f"control-{mark}-{os.getpid()}{ENDING}"
        done = subprocess.run([sys.executable, "-m", "ziglang", "cc", "-shared", *FLAGS, f"-I{OUT}", f"-I{HERE / 'core'}", "-o", str(fresh), *(str(s) for s in sources if s.suffix == ".c")],
                              capture_output=True, text=True, encoding="utf-8", errors="replace")
        if done.returncode:
            raise SystemExit(f"The firmware does not build:\n{done.stderr}")
        fresh.replace(library)
    return library


if __name__ == "__main__":
    print(pc())
