"""A new program for one of our boards, as a file that goes over the line: Firmware/build.py makes it, Link.renew() in link.py sends it, and Firmware/README.md says how it goes."""

from __future__ import annotations

import binascii
import struct
from pathlib import Path

HEAD = struct.Struct("<16sIIIII")           # what it is; the kind of board it is for (arm/buses.toml); the text it was made from; which program it is; its bytes, and their CRC-32
SAYS = b"OpenMechArm new\0"
PAGE = 256
HERE = Path(__file__).resolve().parents[1] / "out" / "software" / "firmware" / "chip"       # where Firmware/build.py puts them, and where they lie on the arm's computer
BY_USB = ("control.uf2", "control-watch.uf2")                                               # the control board's own two


class NewProgram:
    """kind: of the board it is for. mark: of the arm/buses.toml it was made from (Firmware/shared/describe.py): boards that have the same one speak the same. which: a number for this very
    program, which the board says too when it runs it."""

    def __init__(self, kind, mark, program: bytes, which=0):
        self.kind, self.mark, self.which = kind, mark, which
        self.bytes = program.ljust(-(-len(program) // PAGE) * PAGE, b"\xff")
        self.check = binascii.crc32(self.bytes)

    def file(self) -> bytes:
        return HEAD.pack(SAYS, self.kind, self.mark, self.which, len(self.bytes), self.check) + self.bytes


def read(file) -> NewProgram:
    data = Path(file).read_bytes()
    says, kind, mark, which, size, check = HEAD.unpack_from(data) if len(data) > HEAD.size else (b"", 0, 0, 0, 0, 0)
    out = NewProgram(kind, mark, data[HEAD.size:], which)
    if says != SAYS or size != len(data) - HEAD.size or check != out.check:
        raise ValueError(f"{Path(file).name} is no program for a board over the line, or not whole")
    return out


def here(mark, folder=HERE) -> dict:
    """Those that lie on this computer, by the kind of board they are for. One that was made from another text than this computer's own (mark) would never be kept, and one that is not whole neither."""
    found = {}
    for file in sorted(Path(folder).glob("*.new")):
        try:
            its = read(file)
        except ValueError:
            continue
        if its.mark == mark:
            found[its.kind] = its
    return found
