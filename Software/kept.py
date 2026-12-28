"""What a program has to find again when it starts anew, as JSON in one file. Several programs may keep and read the same one at the same moment."""

from __future__ import annotations

import json
import os
import time
from pathlib import Path

PATIENCE = 5.0      # s: Windows refuses a file that another program has open just then


def _patiently(does):
    until = time.monotonic() + PATIENCE
    while True:
        try:
            return does()
        except PermissionError:
            if time.monotonic() > until:
                raise
            time.sleep(0.005)


def read(file, otherwise):
    """What the file holds, or `otherwise` when there is none."""
    try:
        return json.loads(_patiently(lambda: Path(file).read_text(encoding="utf-8")))
    except FileNotFoundError:
        return otherwise


def write(file, value):
    fresh = Path(file).with_suffix(f".{os.getpid()}.new")       # each program its own
    fresh.write_text(json.dumps(value), encoding="utf-8")
    _patiently(lambda: os.replace(fresh, file))                  # whole or not at all, also when the power goes
