"""Do the joints' zeros outlast the power, wherever it goes? Firmware/control/chip/core/kept.c itself, built for the PC, on a flash that is simulated here.

Run:  python Firmware/control/kept_check.py        some seconds

The flash does as its maker says: a byte that is written can only lose ones, 4 KB at a time get them back, and when the power goes in between, what was under way is left half done.
Not seen here: how long a real one takes, and that it wears.
"""

from __future__ import annotations

import ctypes
import random
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from build import ENDING, FLAGS  # noqa: E402

OUT = HERE.parents[1] / "out" / "software" / "kept"
FLASH, SECTOR, PAGE = 4 << 20, 4096, 256
END = FLASH - SECTOR                                    # a program that comes by USB may empty the last 4 KB
START = END - (64 << 10)
HEADERS = {
    "hardware/flash.h": f"""#pragma once
#include <stddef.h>
#include <stdint.h>
#define FLASH_SECTOR_SIZE {SECTOR}u
#define FLASH_PAGE_SIZE {PAGE}u
#define PICO_FLASH_SIZE_BYTES {FLASH}u
void flash_range_erase(uint32_t at, size_t size);
void flash_range_program(uint32_t at, const uint8_t *from, size_t size);
""",
    "hardware/regs/addressmap.h": "extern unsigned char flash[];\n#define XIP_NOCACHE_NOALLOC_NOTRANSLATE_BASE ((__UINTPTR_TYPE__) flash)\n",
    "pins.h": "",
    "flash.c": f"""#include "hardware/flash.h"
_Alignas(4) unsigned char flash[{FLASH}];
static int (*does)(int what, uint32_t at, const uint8_t *from, int size);
void hand(int (*f)(int, uint32_t, const uint8_t *, int)) {{ does = f; }}
void flash_range_erase(uint32_t at, size_t size) {{ does(0, at, 0, (int) size); }}
void flash_range_program(uint32_t at, const uint8_t *from, size_t size) {{ does(1, at, from, (int) size); }}
void program_waits(uint32_t ms) {{ (void) ms; }}
""",
}
DOES = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_int, ctypes.c_uint32, ctypes.POINTER(ctypes.c_uint8), ctypes.c_int)


def built():
    OUT.mkdir(parents=True, exist_ok=True)
    for name, text in HEADERS.items():
        (OUT / name).parent.mkdir(parents=True, exist_ok=True)
        (OUT / name).write_text(text, encoding="utf-8")
    library = OUT / f"kept{ENDING}"
    done = subprocess.run([sys.executable, "-m", "ziglang", "cc", "-shared", *FLAGS, f"-I{OUT}", f"-I{HERE / 'core'}",
                           f"-I{HERE.parent / 'shared'}", f"-I{HERE.parent / 'shared' / 'chip'}", "-o", str(library), str(OUT / "flash.c"), str(HERE / "chip" / "core" / "kept.c")],
                          capture_output=True, text=True, encoding="utf-8", errors="replace")
    if done.returncode:
        raise SystemExit(f"It does not build:\n{done.stderr}")
    return ctypes.CDLL(str(library))


class Flash:
    """cut: bytes that still get done before the power goes; None: it stays."""

    def __init__(self, lib, chance):
        self.lib, self.chance, self.cut, self.erased, self.outside, self.wrong = lib, chance, None, {}, 0, 0
        self.cells = (ctypes.c_uint8 * FLASH).in_dll(lib, "flash")
        self._keep = DOES(self.does)
        lib.hand(self._keep)

    def does(self, erases_or_writes, at, new, size):
        self.outside += at < START or at + size > END or at % (PAGE if erases_or_writes else SECTOR) != 0
        for k in range(size):
            if self.cut == 0:
                break
            self.cut = None if self.cut is None else self.cut - 1
            was = self.cells[at + k]
            self.wrong += bool(erases_or_writes and was != 0xFF)
            self.cells[at + k] = was & new[k] if erases_or_writes else 0xFF
        if self.cut == 0 and size and erases_or_writes == 0:                    # an emptying that broke off: anything may stand there
            for k in range(0, size, 7):
                self.cells[at + k] = self.chance.randrange(256)
        if not erases_or_writes and self.cut != 0:
            self.erased[at] = self.erased.get(at, 0) + 1
        return 0


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    lib, chance, bad = built(), random.Random(1), 0
    flash = Flash(lib, chance)

    def say(good, line):
        nonlocal bad
        bad += not good
        print(("pass  " if good else "FAIL  ") + line, flush=True)

    def fresh(noise=False):
        ctypes.memset(flash.cells, 0xFF, FLASH)
        if noise:
            for k in range(START, END):
                flash.cells[k] = chance.randrange(256)
        flash.cut, flash.erased = None, {}

    def starts(size=52):
        to = (ctypes.c_uint8 * size)()
        lib.port_kept(to, size)
        return bytes(to)

    def keeps(what):
        lib.port_keep(what, len(what))
    some = lambda: bytes(chance.randrange(256) for _ in range(52))

    fresh()
    say(starts() == b"\xFF" * 52, "a new flash: nothing is kept, and it says all ones")
    fresh(noise=True)
    say(starts() == b"\xFF" * 52, "a flash full of something else: nothing is kept")
    fresh()
    starts()
    good = True
    for n in range(3000):
        keeps(new := some())
        if n % 7 == 0 or n > 2900:
            good = good and starts() == new
    say(good and not flash.wrong, "3000 times kept, with starts in between: the last one is always there, and nothing is written over anything")
    fresh()
    starts()
    for _ in range(3000):
        keeps(some())
    most = max(flash.erased.values(), default=0)
    say(0 < most <= 13 and starts() != b"\xFF" * 52, f"3000 times without a start in between: no 4 KB are emptied more than {most} times. They stand 100,000")
    torn, old, tries = 0, 0, 4000
    fresh()
    is_ = starts()
    for _ in range(tries):
        new = some()
        if chance.random() < 0.3:                           # the power goes as it starts, while it empties what is not in use
            flash.cut = chance.randrange(1, SECTOR * 3)
            starts()
            flash.cut = None
            is_, was = starts(), is_
            torn += is_ != was
            continue
        flash.cut = chance.randrange(1, PAGE + 1) if chance.random() < 0.5 else chance.randrange(1, SECTOR + PAGE)
        keeps(new)
        flash.cut = None
        found = starts()
        torn += found not in (is_, new)
        old += found == is_
        is_ = found
    say(torn == 0 and 0 < old < tries, f"the power goes {tries} times while it writes or empties: each time there is what was kept last or the one before, never a mix ({old} times the one before)")
    say(starts(48) == b"\xFF" * 48, "a new program that keeps something of another size begins without it, and does not take the old one for its own")
    say(flash.outside == 0, "nothing outside its 64 KB is touched, above all not the flash's last 4, which a program that comes by USB may empty")
    print("Verdict:", "FAIL" if bad else "pass")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
