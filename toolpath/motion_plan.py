"""From places and directions to joint angles and times: which way round the nozzle is held along the whole path, and how fast it may go.

The choice is a shortest way through a ladder: a rung for each station along the path, on it every pose the arm can take there without
touching anything, and between rungs the time the joints need. (Zhang and others, 2021, do this for printers with a tilting
table; here the nozzle's free turn about itself is the choice, which those machines do not have.)
"""

from __future__ import annotations

import math

import numpy as np

JUMP = math.radians(50.0)       # between two stations no joint turns more: beyond it the arm would have to change its posture
DETOUR = 4.0                    # seconds: what a way through the free air costs, on which the arm may change its posture
PARTING = 12.0                  # the same in the middle of a line, which is parted for it


def choose(options, gaps, speeds, limits, leap, price):
    """options = for each station an array of rows (six angles, bearing, two leans, free turns to each side); gaps = mm between stations; speeds = rad/s; limits = 6 x 2.
    leap = for each station the one before it from which it can also be reached through the free air, with any posture, or -1; price = what that costs.
    The row taken at each station (-1 where the arm goes through the air instead), and the stations reached that way."""
    half = np.ptp(limits, axis=1) / 2
    middle = limits.mean(1)

    def dislike(rows):                  # in seconds for 100 mm of path, so that a change of hold is only made when it lasts
        near_end = np.maximum(np.abs(rows[:, :6] - middle) / half - 0.7, 0.0).max(1)
        straight = np.maximum(math.radians(12.0) - np.abs(rows[:, 4]), 0.0)         # J4 and J6 in one line
        return 10.0 * near_end + 2.0 * straight + 2.0 * np.linalg.norm(rows[:, 7:9], axis=1) + np.maximum(2.0 - rows[:, 9], 0.0)

    far = np.concatenate([[0.0], gaps]) / 100.0
    cost, back = [np.zeros(len(options[0]))], [None]
    for i in range(1, len(options)):
        here, last = options[i], options[i - 1]
        new, best = np.full(len(here), np.inf), np.zeros(len(here), int)
        if len(here) and len(last):
            step = np.abs(here[:, None, :6] - last[None, :, :6])
            need = (step / speeds).max(2)
            each = need + 0.1 * (step / speeds).sum(2) + 5.0 * np.maximum(need - far[i], 0.0)
            each[(step > JUMP).any(2)] = np.inf
            total = cost[-1][None, :] + each
            best = total.argmin(1)
            new = total[np.arange(len(best)), best]
        if leap[i] >= 0:
            j = int(cost[leap[i]].argmin())
            over = cost[leap[i]][j] + price[i]
            best = np.where(over < new, -1 - j, best)
            new = np.minimum(over, new)
        cost.append(new + far[i] * dislike(here) if len(here) else new)
        back.append(best)
    taken, leaps, i = np.full(len(options), -1), [], len(options) - 1
    taken[i] = cost[i].argmin()
    while i > 0:
        k = back[i][taken[i]]
        if k < 0:
            leaps.append(i)
            i, k = leap[i], -1 - k
        else:
            i -= 1
        taken[i] = k
    return taken, leaps


def smoothed(v, rounds):
    """Values led more softly from one to the next; the ends stay."""
    v = v.copy()
    for _ in range(rounds):
        v[1:-1] = v[1:-1] / 2 + (v[:-2] + v[2:]) / 4
    return v


def timed(points, q, wanted, speeds, hardest, accel):
    """Seconds for each step of the path, as short as these allow: the wanted speed of each step, each joint's speed and acceleration (rad/s, rad/s2),
    the nozzle's acceleration (mm/s2). Half of an acceleration is kept for speeding up along the path and half for its bends."""
    long = np.maximum(np.linalg.norm(np.diff(points, axis=0), axis=1), 1e-4)
    slope = np.abs(np.diff(q, axis=0)) / long[:, None]                                  # radians a joint turns for each mm
    top = np.minimum(wanted, (speeds / np.maximum(slope, 1e-9)).min(1))
    way = np.diff(points, axis=0) / long[:, None]
    between = (long[1:] + long[:-1]) / 2
    bend = np.linalg.norm(np.diff(way, axis=0), axis=1) / between
    joint_bend = np.abs(np.diff(np.diff(q, axis=0) / long[:, None], axis=0)) / between[:, None]
    square = np.minimum(accel / 2 / np.maximum(bend, 1e-9), (hardest / 2 / np.maximum(joint_bend, 1e-9)).min(1))
    node = np.concatenate([[1.0], np.minimum(square, np.minimum(top[1:], top[:-1]) ** 2), [1.0]])       # speed squared at each point
    gain = 2 * long * np.minimum(accel / 2, (hardest / 2 / np.maximum(slope, 1e-9)).min(1))
    v = node.tolist()
    g = gain.tolist()
    for i in range(1, len(v)):
        v[i] = min(v[i], v[i - 1] + g[i - 1])
    for i in range(len(v) - 2, -1, -1):
        v[i] = min(v[i], v[i + 1] + g[i])
    v = np.sqrt(np.maximum(v, 1e-4))
    return 2 * long / (v[1:] + v[:-1])
