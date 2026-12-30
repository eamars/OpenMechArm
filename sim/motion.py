"""Small helpers for planned motions: what a joint path asks of the joints."""

from __future__ import annotations

import sys
import tomllib
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "arm"))

DT = 0.01  # seconds between planned points


def allowed_speeds():
    """How fast each joint may turn, degrees per second: its rated speed, or the limit its drive is set to."""
    arm = tomllib.loads((REPO / "arm" / "arm.toml").read_text(encoding="utf-8"))
    catalogue = tomllib.loads((REPO / "arm" / "joints.toml").read_text(encoding="utf-8"))
    return np.array([min(catalogue[j["model"]]["rated_speed"], j["speed_limit"]) for j in arm["joint"]])


def speed_report(path, names):
    """Fastest speed of each joint along a path sampled every DT, against what it is allowed.
    Returns (text lines, True if every joint stays within it)."""
    speed = np.degrees(np.abs(np.diff(path, axis=0)).max(axis=0)) / DT
    allowed = allowed_speeds()
    lines = [f"  {n}: {s:5.0f} deg/s of {r:.0f} allowed" for n, s, r in zip(names, speed, allowed)]
    return lines, bool(np.all(speed <= allowed))
