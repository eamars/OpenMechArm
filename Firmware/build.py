"""Builds the firmware of all boards for the PC, as libraries that the simulator loads (sim/control_board.py, sim/own_boards.py).

Run:  python Firmware/build.py        only what has changed is built again; it goes to out/software/firmware

control/ has two programs, one for each of its processors: core/ leads the arm, watch/ watches it. shared/ is what our own boards have in common. The compiler is
the Python package ziglang. The chip's layer, for the RP2350, comes beside each pc/.
"""

from __future__ import annotations

import hashlib
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out" / "software" / "firmware"
sys.path.insert(0, str(HERE / "control"))

import describe  # noqa: E402

ENDING = {"win32": ".dll", "darwin": ".dylib"}.get(sys.platform, ".so")
FLAGS = ["-std=c11", "-Wl,--export-all-symbols", "-O2", "-Wall", "-Wextra", "-Werror", "-fsanitize=undefined", "-fsanitize-trap=undefined"]      # a slip in the arithmetic ends the run
PROGRAMS = {        # sources, folders with headers, and the headers that are written for it
    "control": (("control/core/*.c", "shared/lines.c", "control/pc/port_pc.c"), ("shared", "control/core"), ("own.h", "said.h", "described.h")),
    "watch": (("control/watch/*.c", "control/core/wire.c", "control/pc/port_pc_watch.c"), ("shared", "control/core", "control/watch"), ("own.h", "said.h", "described.h")),
    **{board: ((f"{board}/*.c", "shared/*.c", "shared/pc/port_pc.c", f"{board}/pc/*.c"), ("shared", board), ("own.h",)) for board in ("t-board", "forearm-board", "tool")},
}


def pc(program="control", other_text=False) -> Path:
    """The library, built if the sources or the arm have changed since. other_text: one that says it was made from another arm/buses.toml."""
    patterns, folders, wanted = PROGRAMS[program]
    sources = sorted(file for pattern in patterns for file in HERE.glob(pattern))
    beside = sorted(file for folder in folders for file in (HERE / folder).glob("*.h"))
    written = {name: text.replace("OWN_MARK 0x", "OWN_MARK 1 + 0x") if other_text else text for name, text in describe.headers().items() if name in wanted}
    mark = hashlib.sha256("".join(written.values()).encode() + b"".join(s.read_bytes() for s in [*sources, *beside]) + " ".join(FLAGS).encode()).hexdigest()[:12]
    library, made = OUT / f"{program}-{mark}{ENDING}", OUT / f"{program}-{mark}-{os.getpid()}"
    if not library.exists():
        made.mkdir(parents=True, exist_ok=True)         # its own folder: another program may be building at the same time
        for name, text in written.items():
            (made / name).write_text(text, encoding="utf-8")
        fresh = made / library.name
        done = subprocess.run([sys.executable, "-m", "ziglang", "cc", "-shared", *FLAGS, f"-I{made}", *(f"-I{HERE / folder}" for folder in folders), "-o", str(fresh), *map(str, sources)],
                              capture_output=True, text=True, encoding="utf-8", errors="replace")
        if done.returncode:
            raise SystemExit(f"The firmware does not build:\n{done.stderr}")
        try:
            fresh.rename(library)                       # never over one that is there: another program may be reading it at this moment
        except OSError:                                 # another program has built the same meanwhile
            if not library.exists():
                raise
        for file in made.iterdir():
            file.unlink()
        made.rmdir()
    return library


if __name__ == "__main__":
    print(*map(pc, PROGRAMS), sep="\n")
