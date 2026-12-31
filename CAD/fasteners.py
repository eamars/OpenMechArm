"""Every screw of the arm, added up into what to buy.

Run:  python CAD/fasteners.py          what to buy (half a minute)
      python CAD/fasteners.py kits     the same screws, one bag for each step of arm/order.toml

The screws between parts, joints and covers come from screws.py: their lengths are settled by the holes and the joints' threads.

The small screws that hold clamps, lugs and boards on the metal come from mounts.py. Each is the longest length sold that goes
no deeper into the metal than mounts.py says, which is as deep as fit.py has checked. What lies under its head is measured on the
outline of the thing it holds, and most of those things are only outlines yet: their screws are first values, and say so. Under
the sunk head of a printed holder UNDER_HEAD of plastic is taken, under an earth lug's screw the lug.
A tool's holder has the same screws each time (CAD/rack/rack_fusion.py), and one stands on the bench for every tool of sim/apps/tool_change.toml. The touch
probe's stands on the base plate.
The printed skin's are counted on its pieces (skin/pieces.toml, skin/seats.toml) and held against the drawing by skin/try_skin.py.
CAD/bought/write_steps.py takes every screw of the arm from here for the whole arm's STEP file, but not the skin's. How many to buy is in BOM.csv; arm/bom.py checks it against this count.
"""

from __future__ import annotations

import math
import sys
import tomllib
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

import numpy as np

import dims
import fit
import mounts
import order
import solids
from screws import HEAD_HIGH, HOLDERS, SCREWS, STEEL, weight

SOLD = [3, 4, 5, 6, 8, 10, 12, 16, 20, 25, 30, 35, 40]        # lengths, mm
HEADS = {3.8: "cap", 5.5: "cap", 7.0: "cap", 10.0: "cap", 13.0: "cap"}      # by head Ø, as in screws.py: socket head cap screws throughout
SETTLED = ("T board carrier", "board tray", "forearm board", "mark's sensor", "wire clamp, shoulder bracket", "wire clamp, base", "wire clamp, J4's back", "wire strap", "wire saddle", "elbow bridge", "wire clamp, forearm", "wire clamp, post", "wire clamp, wrist bracket 1", "camera bracket", "plug post, shoulder", "plug plate")        # things whose real size is in arm/bought.toml; every other small screw is a first value
UNDER_HEAD = {"lock pad": round(dims.PAD_OUT + dims.PAD_DEEP - dims.PAD_SINK - dims.PAD_HEAD[1], 2), "clamp's resistor": 2.5, "forearm board, standoff": 9.6, "wire clamp": 4.0, "wire saddle": 4.0, "wire strap, wrist bracket 1": 2.0, "earth lug": 0.8, "T board carrier": 4.0, "control board, standoff": 11.6}      # mm under the head where the outline says more (assumed)
THROUGH = ("control board, standoff", "forearm board, standoff")     # under these heads lies also the board that stands on it: 1.6 more than the thing itself is high
OTHERS = [           # screws of neither list: (size, length, how many in each, what for, the things of arm/bought.toml that take so many each)
    ("M3", 10, 2, "T boards and the clamp's board, into their printed carriers", ("T board, base", "T board, shoulder", "T board, elbow", "clamp board")),
    ("M3", 6, 4, "the gripper's motor onto its tool plate", ("gripper, motor",)),
    ("M3", 10, 10, "the gripper's pinion, six, and its body, four, onto the motor", ("gripper, body",)),
    ("M3", 20, 2, "the gripper's stops for its jaws", ("gripper, body",)),
    ("M3", 10, 2, "the gripper's rails into its body", ("gripper, rail +", "gripper, rail -")),
    ("M3", 10, 4, "the gripper's jaws onto their carriages", ("gripper, finger +", "gripper, finger -")),
    ("M3", 20, 1, "the gripper's springs, in the jaw", ("gripper, spring +", "gripper, spring -")),
    ("M3", 10, 1, "the gripper's springs, in the body", ("gripper, spring +", "gripper, spring -")),
    ("M3", 10, 2, "the gripper's board onto its body", ("gripper, board",)),
    ("M3", 10, 2, "the gripper's supply board onto its body", ("gripper, supply board",)),
    ("M3", 20, 4, "the touch probe's foot onto its tool plate, from the front", ("touch probe, foot, screw 1's head",)),
    ("M3", 10, 1, "the touch probe's earth lug onto its tool plate, with two wide washers", ("touch probe, foot, screw 1's head",)),
    ("M3", 10, 2, "the touch probe's shank in its foot", ("touch probe, body",)),
    ("M2", 6, 2, "the lock's switch under its bridge", ("lock switch",)),
    ("M2", 6, 5, "the wrist camera's board, four, and its head, one, in their printed bracket", ("camera, wired",)),
    ("M2.5", 8, 4, "the bench's cameras on their printed mounts, through the four inner holes of each",         # those holes are 2.8 wide
     ("front camera", "fixed camera"))]
FINE = 0.05         # mm: how finely the thickness under a head is measured, and how far a drawn outline is trusted


def _starts(name, table):
    return next((v for k, v in table.items() if name.startswith(k)), None)


@lru_cache
def mount_screws():
    """Each screw of mounts.py: (the thing it holds, the part, size, length, head, the point under its head, the way it goes in,
    mm under its head, mm in the metal, whether its length is a first value)."""
    (everything, _), ours, out = fit.everything(), solids.parts(), []
    for part, things, thread, deep, long, into, places in mounts.MOUNTS:
        if things[0].startswith("spare") or thread.startswith("pin"):
            continue
        into = np.array(into, float)
        probes = [solids.Probe(s) for t in things for s in everything[t]]
        beside = fit.under_the_head(into, mounts.HEAD[thread]) if things[0] in ours or things[0] in mounts.SLOTTED else np.zeros((1, 3))          # what is drawn has its screws' holes, an outline has not
        for at in (np.array(p, float) for p in places):
            there = lambda d: any(p.metal(at - d * into + b) for p in probes for b in beside)
            inside = [d for d in np.arange(.25, 40, .25) if there(d)]
            found = max(inside) if inside else 0.0
            found = max([found] + [d for d in np.arange(found + FINE, found + .25, FINE) if there(d)])
            thick = _starts(things[0], UNDER_HEAD) or 99.0
            thick = thick if things[0].startswith(THROUGH) and found else min(found, thick)
            sold = max([s for s in SOLD if s - thick <= long + 2 * FINE] or SOLD[:1])
            out.append((things[0], part, thread.split()[0], sold, HEADS[mounts.HEAD[thread]], at - thick * into, into,
                        thick, sold - thick, not things[0].startswith(SETTLED)))
    return out


def rods():
    """Every screw where it sits, by groups: dict(name, part = what its head sits on or its thread is in, holds = the bought thing it holds or None,
    rods = its thread and its head as (one end, other end, Ø), one after the other, mass)."""
    drawn, joints = solids.parts(), solids.joints()
    for line in SCREWS:
        name, size, long, head, _, part, *_ = line
        at, into = fit.screw_places(line, drawn, joints)
        yield dict(name=name, part=part, holds=None, mass=len(at) * weight(size, long, head),
                   rods=[r for p in at for r in ((p, p + long * into, float(size[1:])), (p, p - HEAD_HIGH[head] * into, head))])
    small = {}                  # the screws of mounts.py, under the name of what each holds
    for thing, part, size, long, _, at, into, *_ in mount_screws():
        d = float(size[1:])
        g = small.setdefault(thing, dict(name=thing, part=part, holds=thing, mass=0.0, rods=[]))
        g["rods"] += [(at, at + long * into, d), (at, at - d * into, 1.8 * d)]
        g["mass"] += STEEL * math.pi / 4 * ((1.8 * d) ** 2 * d + (.85 * d) ** 2 * long)
    yield from small.values()


def listed():
    """Every screw once: (size, length, head, class, how many, what for, the group of screws.py or the thing of mounts.py).
    Class 12.9 for every screw that holds metal: into a joint its maker asks for it, and between our own parts it makes one
    class to buy for each size. Any class for what only holds a cover, a
    clamp, a lug or a board."""
    for name, size, long, head, _, part, _, count, circle, *_ in SCREWS:
        yield size, long, HEADS[head], "any" if part.endswith("cover") else "12.9", count, name, name
    holders = len(tomllib.loads((Path(__file__).resolve().parents[1] / "sim" / "apps" / "tool_change.toml").read_text(encoding="utf-8"))["holders"]["at"])
    for what, (long, each, at_every) in HOLDERS.items():
        yield "M8", long, "cap", "12.9", each * (holders if at_every else 1), what, what
    for size, long, each, what, things in OTHERS:
        for thing in things:
            yield size, long, "cap", "any", each, what, thing
    skin = Path(__file__).resolve().parent / "skin"
    for p in tomllib.loads((skin / "pieces.toml").read_text(encoding="utf-8"))["piece"]:
        if p["screws"]:
            yield "M3", 10, "cap", "any", p["screws"], "the printed skin", p["name"]
    for s in tomllib.loads((skin / "seats.toml").read_text(encoding="utf-8"))["seat"]:
        yield ("M3", 6, "cap", "any", 2, "light boards into the skin", s["name"]) if s["of"] == "light" else ("M3", 10, "cap", "any", 2, "a fan into the skin", s["name"])
    held = defaultdict(int)
    for thing, _, size, sold, head, _, _, _, _, first in mount_screws():
        held[size, sold, head, thing.split(",")[0] + (" (first value)" if first else ""), thing] += 1
    for (size, sold, head, what, thing), count in held.items():
        yield size, sold, head, "any", count, what, thing


def kits():
    """One bag for each step that takes screws: [(the step's number, what is done, {(size, length, head, class): how many})]; and what is in no bag, or in two."""
    every, known = list(listed()), [*fit.everything()[0], *order.skin()]
    out, bags = [], defaultdict(int)
    for i, step in enumerate(order.steps(), 1):
        bag, now = defaultdict(int), {*step.get("screws", []), *order._names(step, known)}
        for k, (size, long, head, grade, count, _, key) in enumerate(every):
            if key in now:
                bag[size, long, head, grade] += count
                bags[k] += 1
        if bag:
            out.append((i, step["do"], dict(bag)))
    return out, [f"{count} x {size} x {long}, {what} ({key}): in {bags[k] or 'no'} bag{'s' * (bags[k] > 1)}, as {'that many steps fit' if bags[k] else 'no step of arm/order.toml fits'} it"
                 for k, (size, long, _, _, count, what, key) in enumerate(every) if bags[k] != 1]


def short():
    """The screws of mounts.py that, at a length that is sold, hold by less than one and a half diameters, or have nothing found under the head: sentences.
    The thing held has to be drawn for a screw that fits."""
    return [f"{thing}, on the {part}: {size} x {sold}, {held:.1f} mm in the metal" for thing, part, size, sold, held in
            sorted({(thing, part, size, sold, round(held, 1)) for thing, part, size, sold, _, _, _, thick, held, _ in mount_screws() if held < mounts.SHORT.get(thing, fit.IN_METAL * float(size[1:])) - .01 or thick < .5})]


def _by(row):
    return ["cap", "low cap", "button", "sunk"].index(row[2]), float(row[0][1:]), row[1], ["12.9", "10.9", "any"].index(row[3])


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    every = list(listed())
    if sys.argv[1:] == ["kits"]:
        bags, astray = kits()
        for i, do, bag in bags:
            print(f"{i:>3}  {'; '.join(f'{n} x {size} x {long} {head} {grade}' for (size, long, head, grade), n in sorted(bag.items(), key=lambda b: _by(b[0])))}")
            print(f"     {do[:150]}")
        print(f"{sum(n for _, _, bag in bags for n in bag.values())} screws in {len(bags)} bags")
        print(*(f"FAIL  {a}" for a in astray), sep="\n", end="")
        return int(bool(astray))
    rows = defaultdict(list)
    for size, long, head, grade, count, what, _ in every:
        rows[size, long, head, grade].append((count, what))
    print(f"{'screw':<12}{'head':<9}{'class':<7}{'on the arm':>10}   for")
    for key in sorted(rows, key=_by):
        merged = defaultdict(int)
        for count, what in rows[key]:
            merged[what] += count
        print(f"{key[0] + ' x ' + str(key[1]):<12}{key[2]:<9}{key[3]:<7}{sum(merged.values()):>10}   {'; '.join(f'{c} {n}' for n, c in merged.items())}")
    print(f"{sum(r[4] for r in every)} screws")
    print("\nTo buy, one class for each size and head, the strongest that any of its places asks for; a quarter more, in tens:")
    best = {}
    for size, long, head, grade, count, _, _ in every:
        had, was = best.get((size, long, head), (0, "any"))
        best[size, long, head] = had + count, min(was, grade, key=["12.9", "10.9", "any"].index)
    print(f"{'screw':<12}{'head':<9}{'class':<7}{'on the arm':>10}{'buy':>6}")
    for key in sorted(best, key=lambda k: _by((*k, "any"))):
        count, grade = best[key]
        print(f"{key[0] + ' x ' + str(key[1]):<12}{key[2]:<9}{grade:<7}{count:>10}{math.ceil(count * 1.25 / 10) * 10:>6}")
    wrong = short()
    if wrong:
        print("\nHolding by less than one and a half diameters, or nothing found under the head. The thing held has to be drawn for a screw that fits:")
        print(*(f"  FAIL  {w}" for w in wrong), sep="\n")
    return int(bool(wrong))


if __name__ == "__main__":
    raise SystemExit(main())
