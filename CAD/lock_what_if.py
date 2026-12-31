"""What does the tool lock do when a pad is worn or missing, or something lies on a ramp or under a ball? The sums behind those rows of docs/tool-change.md, "What if".

Run:  python CAD/lock_what_if.py          (a minute)

J6 turns the ring until it reaches its torque. So whatever is wrong with a height shows in the angle at which the lock is tight, and the arm leaves a tool whose lock gets tight outside
dims.MOUNT_SHUTS. In between nobody notices, and what counts is how firmly the tool then sits: at how many N·m the first of its three balls lifts. The ring is a spring between three
pads and three heads, as in tool_mount.py, whose sizes, friction and pulls these are. A head and a pad can only push. All else is as drawn. Nothing here has been measured.
"""

from __future__ import annotations

import itertools
import math
import sys

import numpy as np

import dims as D
import ring as lock
import tool_mount as T

RISE = D.RAMP_RISE              # mm a degree
plane = lambda angles: np.column_stack([np.ones(3), [lock.spot(a) for a in angles]])
TIPS = plane(D.MOUNT_STUDS) @ np.linalg.inv(plane(D.MOUNT_PADS))       # how far each head's place on the ring moves for each mm at each pad
ASKED = 4.1                     # N·m: the heaviest tool as the arm speeds up (tool_mount.py)
DOWN = lambda turned: max(0.0, D.PAD_OUT - (D.RAMP_ENDS - turned) * RISE)       # mm between the ring and the flange's wall, where a pad is missing


def presses(gives, turned, pads, heads, missing=None):
    """N at each head and at each pad, the ring so many degrees from open. pads, heads: mm by which something there makes the lock tighter. A missing pad's place is the flange's wall."""
    pads = np.where(np.arange(3) == missing, -DOWN(turned), np.array(pads, float))
    lies = RISE * (turned - T.begins()) + TIPS @ pads + heads
    ways = list(itertools.product((True, False), repeat=3))
    for pull, rest in itertools.product(ways, ways):        # which heads pull, and which pads bear: the one choice in which nothing pulls that should push
        k, up = [i for i in range(3) if pull[i]], [i for i in range(3) if not rest[i]]       # up: there the ring comes off its pad
        n, tips = len(k), TIPS[np.ix_(k, up)]
        a = np.block([[gives[np.ix_(k, k)], -tips], [tips.T, np.zeros((len(up), len(up)))]])
        if not n or len(up) > n or np.linalg.matrix_rank(a, tol=1e-12) < len(a):
            continue
        its = np.linalg.solve(a, np.append(lies[k], np.zeros(len(up))))
        force, off = np.zeros(3), np.zeros(3)
        force[k], off[up] = its[:n], its[n:]
        under, short = TIPS.T @ force, lies + TIPS @ off - gives @ force
        if min(force.min(), under.min()) > -1e-6 and off.min() > -1e-9 and short.max() < 1e-6:
            return force, under
    return np.zeros(3), np.zeros(3)


def torque(force, under, rub, missing=None):
    """N·m at the ring, all rubbing alike."""
    slopes = np.where(np.arange(3) == missing, rub, math.tan(math.radians(D.RAMP_SLOPE) + math.atan(rub)))
    return D.MOUNT_AT * (float(under @ slopes) + rub * force.sum()) / 1000


def shuts(gives, pads=(0, 0, 0), heads=(0, 0, 0), missing=None):
    """For the least and the most pull: degrees from open where J6 reaches its torque, None if never; and N·m at which a ball lifts."""
    out, asked = [], T._j6()["shut_torque"]
    for share, rub in zip(T.arrives(), T.RUB[::-1]):
        for turned in np.arange(0.0, D.MOUNT_SHUTS[1] + 0.51, 0.1):
            force, under = presses(gives, turned, pads, heads, missing)
            if torque(force, under, rub, missing) >= asked * share:
                out.append((turned, float(T.lifts(force)[0])))
                break
        else:
            out.append((None, 0.0))
    return out


def said(rows):
    words = []
    for turned, firm in rows:
        inside = turned is not None and D.MOUNT_SHUTS[0] <= turned <= D.MOUNT_SHUTS[1]
        words.append("not tight by 29.5°: the arm leaves the tool" if turned is None or turned > D.MOUNT_SHUTS[1] else f"tight at {turned:4.1f}°, a ball lifts at {firm:3.1f} N·m" + ("" if inside else ": the arm leaves the tool"))
    return "; ".join(words)


def grain(by, contact):
    """A hard grain of so many mm between a ball and one of its pins, the other five contacts shut: mm by which each head pulls harder at the ring, and by which the tool's end, 100 mm out, goes aside."""
    moved, base = np.linalg.solve(T.ROWS, np.eye(6)[contact] * by), np.array(T.mounts.on_flange(0, 0, T.FACE))
    at = lambda p: moved[:3] + np.cross(moved[3:], p)
    return [at(np.array(T.mounts.on_flange(D.MOUNT_AT, a, T.FACE)) - base)[0] for a in D.MOUNT_STUDS], float(np.linalg.norm(at(np.array([100.0, 0, 0]))[1:]))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    gives = lock.Ring().give(D.MOUNT_TURN) + np.eye(3) * 3e-5               # with the wall, the screws and the contacts, as in tool_mount.py
    worst = lambda cases: min(cases, key=lambda its: its[0][1])             # by how firmly the tool sits at the least pull
    line = lambda what, rows, more="": print(f"  {what:<52} {said(rows)}{more}")
    chip = lambda by: worst([shuts(gives, pads=np.eye(3)[k] * by) for k in range(3)])
    grit = lambda by: worst([shuts(gives, heads=grain(by, k)[0]) for k in range(6)])
    print(f"For the least pull that J6 gives; for the most. The heaviest tool asks for {ASKED} N·m as the arm speeds up. The arm leaves a tool whose lock is tight before {D.MOUNT_SHUTS[0]:g}° from open or after {D.MOUNT_SHUTS[1]:g}°\n")
    line("all as drawn", shuts(gives))
    for by in (0.13, 0.3):
        line(f"all three pads worn by {by} mm", shuts(gives, pads=(-by,) * 3))
    for k, at in enumerate(D.MOUNT_PADS):
        line(f"the pad at {at % 360:.0f}° is missing", shuts(gives, missing=k))
    for by in (0.1, 0.2, 0.4, 0.6, 1.1):
        line(f"a hard chip of {by} mm between a ramp and its pad", chip(by))
    for by in (0.1, 0.2, 0.3, 0.8, 1.5):
        line(f"a hard grain of {by} mm between a ball and a pin", grit(by), f"; the tool's end up to {max(grain(by, k)[1] for k in range(6)):.2f} mm off")
    for what, its in (("chip", chip), ("grain", grit)):
        firm = [by for by in np.arange(0.02, 0.6, 0.02) if its(by)[0][1] >= ASKED]
        print(f"  With a {what} of up to {max(firm):.2f} mm the heaviest tool still sits firmly at the least pull")


if __name__ == "__main__":
    main()
