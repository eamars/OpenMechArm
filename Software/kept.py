"""What a program has to find again when it starts anew, as JSON in one file."""

from __future__ import annotations

import json
import os
from pathlib import Path


def read(file, otherwise):
    """What the file holds, or `otherwise` when there is none."""
    return json.loads(Path(file).read_text(encoding="utf-8")) if Path(file).exists() else otherwise


def write(file, value):
    fresh = Path(file).with_suffix(".new")
    fresh.write_text(json.dumps(value), encoding="utf-8")
    os.replace(fresh, file)                                     # whole or not at all, also when the power goes
