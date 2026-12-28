"""A new program for one of our boards, as a file that goes over the line: Firmware/build.py makes it, Link.renew() in link.py sends it, and Firmware/README.md says how it goes."""

from __future__ import annotations

import binascii
import struct
from pathlib import Path

HEAD = struct.Struct("<16sIIII")            # what it is; the kind of board it is for (arm/buses.toml); what it was made from; its bytes, and their CRC-32
SAYS = b"OpenMechArm new\0"
PAGE = 256


class NewProgram:
    """kind: of the board it is for. mark: of the arm/buses.toml it was made from (Firmware/shared/describe.py)."""

    def __init__(self, kind, mark, program: bytes):
        self.kind, self.mark = kind, mark
        self.bytes = program.ljust(-(-len(program) // PAGE) * PAGE, b"\xff")
        self.check = binascii.crc32(self.bytes)

    def file(self) -> bytes:
        return HEAD.pack(SAYS, self.kind, self.mark, len(self.bytes), self.check) + self.bytes


def read(file) -> NewProgram:
    data = Path(file).read_bytes()
    says, kind, mark, size, check = HEAD.unpack_from(data) if len(data) > HEAD.size else (b"", 0, 0, 0, 0)
    out = NewProgram(kind, mark, data[HEAD.size:])
    if says != SAYS or size != len(data) - HEAD.size or check != out.check:
        raise ValueError(f"{Path(file).name} is no program for a board over the line, or not whole")
    return out
