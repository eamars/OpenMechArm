"""Builds the firmware of all boards for the PC, as libraries that the simulator loads (sim/control_board.py, sim/own_boards.py); and for their own chip, as files that go onto a module.

Run:  python Firmware/build.py        for the PC. Only what has changed is built again; it goes to out/software/firmware
      python Firmware/build.py chip   for the chip: out/software/firmware/chip/<board>.uf2, with what each takes of the chip's memory and how often its light flashes; beside it <board>.new, the same for
                                      a board that is in the arm already, over the line (Software/new_program.py). What has to be installed for it is in Firmware/README.md

control/ has two programs, one for each of its processors: core/ leads the arm, watch/ watches it. shared/ is what our own boards have in common. The compiler is
the Python package ziglang. The chip's layer, for the RP2350, is beside each pc/, in chip/.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import struct
import subprocess
import sys
from pathlib import Path
from shutil import which

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out" / "software" / "firmware"
sys.path[:0] = [str(HERE / "control"), str(HERE), str(HERE.parent / "Software")]

import describe  # noqa: E402
import new_program  # noqa: E402
import pins  # noqa: E402

ENDING = {"win32": ".dll", "darwin": ".dylib"}.get(sys.platform, ".so")
FLAGS = ["-std=c11", "-Wl,--export-all-symbols", "-O2", "-Wall", "-Wextra", "-Werror", "-fsanitize=undefined", "-fsanitize-trap=undefined"]      # a slip in the arithmetic ends the run
PROGRAMS = {        # sources, folders with headers, and the headers that are written for it
    "control": (("control/core/*.c", "shared/lines.c", "control/pc/port_pc.c"), ("shared", "control/core"), ("own.h", "said.h", "described.h")),
    "watch": (("control/watch/*.c", "control/core/wire.c", "control/core/rule.c", "control/pc/port_pc_watch.c"), ("shared", "control/core", "control/watch"), ("own.h", "said.h", "described.h")),
    **{board: ((f"{board}/*.c", "shared/*.c", "shared/pc/port_pc.c", f"{board}/pc/*.c"), ("shared", board), ("own.h", "pins.h")) for board in ("t-board", "forearm-board", "tool")},
}
CHIP = {"control": "control board, first processor", "control-watch": "control board, watch", "t-board": "T board", "forearm-board": "forearm board", "gripper-board": "gripper's board"}        # the file, and whose pins it has, by their names in pins.toml
OVER_THE_LINE = {"t-board": "t-board", "forearm-board": "forearm-board", "gripper-board": "tool"}          # each with its folder. The other two sit on the control board, where a USB cable reaches them
MADE = OUT / "chip" / "made-from.txt"
NOT_HERE = 3                    # what this ends with when the chip's tools are not there: check.py then says "not tried"
FIRST, SECOND, SIZE = 0x002000, 0x102000, 0x100000      # the two places for programs in the flash, bytes. Before them the chip reads how it is divided; near its end lies what the control board keeps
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


def _divided():
    """How the flash is divided, for the maker's picotool. The two places belong together: of two programs the chip starts the newer, and as ours have no number, the one in the first."""
    all_of_us, kib = {"secure": "rw", "nonsecure": "rw", "bootloader": "rw"}, lambda n: f"{n // 1024}K"
    place = lambda k, at, **more: {"name": "AB"[k], "id": k, "start": kib(at), "size": kib(SIZE), "families": ["rp2350-arm-s"], "permissions": all_of_us, **more}
    return json.dumps({"version": [1, 0], "unpartitioned": {"families": ["absolute"], "permissions": all_of_us}, "partitions": [place(0, FIRST), place(1, SECOND, link=["a", 0])]}, indent=1)


def _places():
    return "\n".join(["// Written by Firmware/build.py", "#pragma once", *(f"#define PLACE_{name} 0x{value:06X}" for name, value in (("FIRST", FIRST), ("SECOND", SECOND), ("SIZE", SIZE))), ""])


def _for(name):
    """(the kind of board a program is for, what it was made from), as it says them itself on the line."""
    own, its = describe.headers()["own.h"], pins.header(CHIP[name])
    kind = re.search(r"#define TOOL_KIND (\d+)", its) or re.search(rf"#define KIND_{name.upper().replace('-', '_')} (\d+)", own)
    return int(kind[1]), int(re.search(r"#define OWN_MARK 0x([0-9A-F]+)u", own)[1], 16)


def _sum(name):
    """Which program this is: a number that changes with everything one of our boards' programs is made from, but for the chip's own library. A sum over the finished program would not do: the chip
    itself changes a mark in there when it is kept."""
    files = [f for folder in ("shared", OVER_THE_LINE[name]) for f in sorted((HERE / folder).rglob("*.[ch]")) if "pc" not in f.parts] + [HERE / "CMakeLists.txt"]
    text = describe.headers()["own.h"] + pins.header(CHIP[name]) + _places()
    return int(hashlib.sha256(text.encode() + b"".join(f.read_bytes().replace(b"\r\n", b"\n") for f in files)).hexdigest()[:8], 16) or 1


def _first_file(divided, program):
    """What goes onto a module by USB, once: how its flash is divided, the program in the first place, and nothing in the second. Of the kind "absolute", which the chip writes just where it says,
    whatever is on the module (its start-up program, varm_nsboot.c)."""
    nothing = b"\xFF" * 256                             # the first of 4 KB, and the chip empties all of them
    pages = [(at + k, data[k:k + 256].ljust(256, b"\xFF")) for at, data in ((0, divided), (0x1000, nothing), (FIRST, program), (SECOND, nothing)) for k in range(0, len(data), 256)]
    block = "<8I476sI"
    return b"".join(struct.pack(block, 0x0A324655, 0x9E5D5157, 0x2000, 0x10000000 + at, 256, n, len(pages), 0xE48BFF57, page, 0x0AB16F30) for n, (at, page) in enumerate(pages))


def _mark():
    """Of everything the programs for the chip are made from, but for the chip's own library."""
    text = "".join(describe.headers().values()) + "".join(map(pins.header, CHIP.values())) + _divided() + _places()
    files = sorted(f for f in HERE.rglob("*.[ch]") if "pc" not in f.parts) + [HERE / "CMakeLists.txt"]
    return hashlib.sha256(text.encode() + b"".join(f.read_bytes().replace(b"\r\n", b"\n") for f in files)).hexdigest()[:16]


def behind():
    """Whether the files for the chip are still those of the sources, in words."""
    if not MADE.exists():
        return ["not built in this copy yet: python Firmware/build.py chip"]
    return [] if MADE.read_text(encoding="utf-8") == _mark() else ["the sources have changed since they were built: python Firmware/build.py chip"]


def _tools():
    """The surroundings in which the programs are built for the chip, and what is missing in them. What is set or on the path is taken as it is. The rest is looked for where Raspberry Pi's
    extension for VS Code puts it, the newest of each, and the pico-sdk beside what is built here as well."""
    around, brought = dict(os.environ), Path.home() / ".pico-sdk"

    def newest(what, inside=""):
        there = [p for p in (brought / what).glob("*") if (p / inside).is_dir()]
        return max(there, key=lambda p: [int(n) for n in re.findall(r"\d+", p.name)]) / inside if there else None
    beside = OUT.parent / "chip" / "pico-sdk"
    for name, place in (("PICO_SDK_PATH", newest("sdk") or (beside if beside.is_dir() else None)), ("PICO_TOOLCHAIN_PATH", newest("toolchain")), ("picotool_DIR", newest("picotool", "picotool"))):
        if not around.get(name) and place:
            around[name] = place.as_posix()
    for what, place in (("cmake", newest("cmake", "bin")), ("ninja", newest("ninja"))):
        if not which(what) and place:
            around["PATH"] = f"{place}{os.pathsep}{around['PATH']}"
    return around, [name for name in ("PICO_SDK_PATH", "PICO_TOOLCHAIN_PATH") if not around.get(name)] + [what for what in ("cmake", "ninja", "git") if not which(what, path=around["PATH"])]


def chip() -> list[Path]:
    """The files for the modules."""
    around, missing = _tools()
    if missing:
        print(f"Not found: {', '.join(missing)}. What the firmware needs to be built for its chip is in Firmware/README.md")
        raise SystemExit(NOT_HERE)
    out, mark = OUT / "chip", _mark()
    written = {f"{name}/{file}": text for name, processor in CHIP.items() for file, text in {**describe.headers(), "pins.h": pins.header(processor)}.items()} \
        | {f"{name}/sum.h": f"// Written by Firmware/build.py\n#pragma once\n#define PROGRAM_SUM 0x{_sum(name):08X}u\n" for name in OVER_THE_LINE} | {"places.json": _divided(), "places.h": _places()}
    for file, text in written.items():
        at = out / "written" / file
        if not at.exists() or at.read_text(encoding="utf-8") != text:               # an unchanged one is left alone, so that nothing is compiled for it
            at.parent.mkdir(parents=True, exist_ok=True)
            at.write_text(text, encoding="utf-8")
    cmake = which("cmake", path=around["PATH"])
    for step in ([cmake, "-G", "Ninja", "-S", HERE, "-B", out / "build", f"-DWRITTEN={(out / 'written').as_posix()}"], [cmake, "--build", out / "build"]):
        done = subprocess.run([str(s) for s in step], env=around, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if done.returncode:
            said = f"{done.stdout}\n{done.stderr}".splitlines()
            wrong = [line for line in said if re.search(r"error|undefined reference|overflowed", line, re.I) and " -c " not in line]
            raise SystemExit("The firmware does not build for its chip:\n" + "\n".join(wrong[:20] or said[-30:]))
    files, divided = [out / f"{name}.uf2" for name in CHIP], (out / "build" / "places.bin").read_bytes()
    for file in files:
        file.write_bytes(_first_file(divided, (out / "build" / f"{file.stem}.bin").read_bytes()))
    for name in OVER_THE_LINE:
        (out / f"{name}.new").write_bytes(new_program.NewProgram(*_for(name), (out / "build" / f"{name}-new.bin").read_bytes(), _sum(name)).file())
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
            print(f"{file}: {program / 1024:.0f} KB of program and {keeps / 1024:.0f} KB beside it, of {MEMORY // 1024}. Flashes {pins.flashes(CHIP[file.stem])}")
    else:
        print(*map(pc, PROGRAMS), sep="\n")
