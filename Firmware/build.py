"""Builds the firmware of all boards for the PC, as libraries that the simulator loads (sim/control_board.py, sim/own_boards.py); and for their own chip, as files that go onto a module.

Run:  python Firmware/build.py        for the PC. Only what has changed is built again; it goes to out/software/firmware
      python Firmware/build.py chip   for the chip: out/software/firmware/chip/<board>.uf2, with what each takes of the chip's memory. What has to be installed for it is in Firmware/README.md

control/ has two programs, one for each of its processors: core/ leads the arm, watch/ watches it. shared/ is what our own boards have in common. The compiler is
the Python package ziglang. The chip's layer, for the RP2350, is beside each pc/, in chip/.
"""

from __future__ import annotations

import hashlib
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out" / "software" / "firmware"
sys.path[:0] = [str(HERE / "control"), str(HERE)]

import describe  # noqa: E402
import pins  # noqa: E402

ENDING = {"win32": ".dll", "darwin": ".dylib"}.get(sys.platform, ".so")
FLAGS = ["-std=c11", "-Wl,--export-all-symbols", "-O2", "-Wall", "-Wextra", "-Werror", "-fsanitize=undefined", "-fsanitize-trap=undefined"]      # a slip in the arithmetic ends the run
PROGRAMS = {        # sources, folders with headers, and the headers that are written for it
    "control": (("control/core/*.c", "shared/lines.c", "control/pc/port_pc.c"), ("shared", "control/core"), ("own.h", "said.h", "described.h")),
    "watch": (("control/watch/*.c", "control/core/wire.c", "control/pc/port_pc_watch.c"), ("shared", "control/core", "control/watch"), ("own.h", "said.h", "described.h")),
    **{board: ((f"{board}/*.c", "shared/*.c", "shared/pc/port_pc.c", f"{board}/pc/*.c"), ("shared", board), ("own.h", "pins.h")) for board in ("t-board", "forearm-board", "tool")},
}
CHIP = {"control": "control board, first processor", "control-watch": "control board, watch", "t-board": "T board", "forearm-board": "forearm board", "gripper-board": "gripper's board"}        # the file, and whose pins it has, by their names in pins.toml
MADE = OUT / "chip" / "made-from.txt"
MEMORY = 520 * 1024                                                                                         # bytes the chip has. A program runs from there


def pc(program="control", other_text=False) -> Path:
    """The library, built if the sources or the arm have changed since. other_text: one that says it was made from another arm/buses.toml."""
    patterns, folders, wanted = PROGRAMS[program]
    sources = sorted(file for pattern in patterns for file in HERE.glob(pattern))
    beside = sorted(file for folder in folders for file in (HERE / folder).glob("*.h"))
    written = {name: text.replace("OWN_MARK 0x", "OWN_MARK 1 + 0x") if other_text else text for name, text in describe.headers().items() if name in wanted}
    if "pins.h" in wanted:
        written["pins.h"] = pins.header(CHIP.get(program, CHIP["gripper-board"]))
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


def _mark():
    """Of everything the programs for the chip are made from, but for the chip's own library."""
    text = "".join(describe.headers().values()) + "".join(map(pins.header, CHIP.values()))
    files = sorted(f for f in HERE.rglob("*.[ch]") if "pc" not in f.parts) + [HERE / "CMakeLists.txt"]
    return hashlib.sha256(text.encode() + b"".join(f.read_bytes().replace(b"\r\n", b"\n") for f in files)).hexdigest()[:16]


def behind():
    """Whether the files for the chip are still those of the sources, in words."""
    if not MADE.exists():
        return ["not built in this copy yet: python Firmware/build.py chip"]
    return [] if MADE.read_text(encoding="utf-8") == _mark() else ["the sources have changed since they were built: python Firmware/build.py chip"]


def chip() -> list[Path]:
    """The files for the modules."""
    if missing := [what for what in ("PICO_SDK_PATH", "PICO_TOOLCHAIN_PATH") if not os.environ.get(what)] + [what for what in ("cmake", "ninja", "git") if not shutil.which(what)]:
        raise SystemExit(f"Not found: {', '.join(missing)}. What the firmware needs to be built for its chip is in Firmware/README.md")
    out, mark = OUT / "chip", _mark()
    for name, processor in CHIP.items():
        for file, text in {**describe.headers(), "pins.h": pins.header(processor)}.items():
            at = out / "written" / name / file
            if not at.exists() or at.read_text(encoding="utf-8") != text:           # an unchanged one is left alone, so that nothing is compiled for it
                at.parent.mkdir(parents=True, exist_ok=True)
                at.write_text(text, encoding="utf-8")
    for step in (["cmake", "-G", "Ninja", "-S", HERE, "-B", out / "build", f"-DWRITTEN={(out / 'written').as_posix()}"], ["cmake", "--build", out / "build"]):
        done = subprocess.run([str(s) for s in step], capture_output=True, text=True, encoding="utf-8", errors="replace")
        if done.returncode:
            said = f"{done.stdout}\n{done.stderr}".splitlines()
            wrong = [line for line in said if re.search(r"error|undefined reference|overflowed", line, re.I) and " -c " not in line]
            raise SystemExit("The firmware does not build for its chip:\n" + "\n".join(wrong[:20] or said[-30:]))
    files = [Path(shutil.copy2(out / "build" / f"{name}.uf2", out / f"{name}.uf2")) for name in CHIP]
    MADE.write_text(mark, encoding="utf-8")
    return files


def takes(name):
    """Bytes of the chip's memory: the program with its fixed data, and what it keeps while it runs."""
    where = {m[2]: int(m[1], 16) for m in re.finditer(r"^\s+0x([0-9a-f]+)\s+(__\w+)\s+=", (OUT / "chip" / "build" / f"{name}.elf.map").read_text(encoding="utf-8"), re.M)}
    return where["__bss_start__"] - 0x20000000, where["__bss_end__"] - where["__bss_start__"]


if __name__ == "__main__":
    if sys.argv[1:] == ["chip"]:
        for file in chip():
            program, keeps = takes(file.stem)
            print(f"{file}: {program / 1024:.0f} KB of program and {keeps / 1024:.0f} KB beside it, of {MEMORY // 1024}")
    else:
        print(*map(pc, PROGRAMS), sep="\n")
