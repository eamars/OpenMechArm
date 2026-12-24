"""Runs a circuit in ngspice, the simulator that KiCad brings along, and gives its volts and amps back as arrays.

    t, v = run(netlist, ["out", "i(vin)"])          # t in s; v["out"] in V; the netlist holds its own .tran line

The netlist is plain SPICE, the first line its title. Needs KiCad 10 in its usual place.
"""

import ctypes as c
import os
from pathlib import Path

import numpy as np

KICAD = Path(os.environ.get("KICAD_BIN", r"C:\Program Files\KiCad\10.0\bin"))


class _Vector(c.Structure):
    _fields_ = [("name", c.c_char_p), ("type", c.c_int), ("flags", c.c_short), ("real", c.POINTER(c.c_double)), ("complex", c.c_void_p), ("length", c.c_int)]


_TEXT = c.CFUNCTYPE(c.c_int, c.c_char_p, c.c_int, c.c_void_p)
_EXIT = c.CFUNCTYPE(c.c_int, c.c_int, c.c_bool, c.c_bool, c.c_int, c.c_void_p)
_said, _lib = [], None


@_TEXT
def _hear(text, *_):
    _said.append(text.decode(errors="replace"))
    return 0


@_EXIT
def _left(*_):
    return 0


def _library():
    global _lib
    if _lib is None:
        os.add_dll_directory(str(KICAD))
        _lib = c.CDLL(str(KICAD / "ngspice.dll"))
        _lib.ngGet_Vec_Info.restype = c.POINTER(_Vector)
        _lib.ngSpice_Init(_hear, None, _left, None, None, None, None)
    return _lib


def run(netlist, wanted):
    lib = _library()
    _said.clear()
    rows = [line.encode() for line in netlist.strip().splitlines()]
    rows += [] if rows[-1].strip().lower() == b".end" else [b".end"]
    lib.ngSpice_Command(b"destroy all")
    failed = lib.ngSpice_Circ((c.c_char_p * (len(rows) + 1))(*rows, None)) or lib.ngSpice_Command(b"run")
    out = {}
    for name in ["time", *wanted]:
        found = lib.ngGet_Vec_Info(name.encode())
        if failed or not found or not found.contents.length:
            raise RuntimeError(f"ngspice gives no {name}:\n" + "\n".join(_said[-25:]))
        out[name] = np.ctypeslib.as_array(found.contents.real, (found.contents.length,)).copy()
    return out.pop("time"), out
