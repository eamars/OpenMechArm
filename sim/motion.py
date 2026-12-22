"""Small helpers for planned motions: poses along a move, and what a joint path asks of the joints."""

from __future__ import annotations

import math
import sys
import tomllib
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "arm"))

import kinematics  # noqa: E402

DT = 0.01  # seconds between planned points


def ease(n):
    """n+1 values from 0 to 1 that start and stop gently."""
    s = np.linspace(0.0, 1.0, n + 1)
    return s * s * (3.0 - 2.0 * s)


def steps(seconds):
    return max(1, int(round(seconds / DT)))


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


def upright_poses(points, heading_deg):
    """Poses for carrying something upright: the working point at each of `points`, the tool
    face's `up` along +Z, and its `out` level, pointing along each heading (degrees from +X)."""
    poses = []
    for p, h in zip(points, heading_deg):
        out = [math.cos(math.radians(h)), math.sin(math.radians(h)), 0.0]
        poses.append(kinematics.pose([0.0, 0.0, 1.0], out, p))
    return poses
