"""Can a hand get to every plug, lug and USB socket of our boards with the arm together and its skin on?

Run:  python Hardware/boards/plugs.py                    every one; some minutes
      python Hardware/boards/plugs.py "T board, base"    only those of one board

For each it looks for the way of least trouble:
  plug   it goes straight out of its socket as far as it sits in it, and its wires behind it. Then a hand comes to its back: two fingers, or a pair of long thin pliers, from behind it, from
         either side of it or from square above the board
  lug    a hex key stands on its screw: a long straight one with its handle, an ordinary one with its long arm in the screw, or with its short arm, the long one
         then turning by a sixth, until it finds its next hold, with a finger at its end
  USB    a common cable's plug, 25 mm long and 6.5 thick, goes in and its cable bends away; or an angled one, that turns away from the board after 14 mm
What stands before that comes off first, by CAD/ways_out.py: a shell with all that sits in it, or a part with its own screws. Wires do not count: they are held aside,
and so are the two temperature sensors that hang free on theirs.

The arm stands in its zero pose. Where that does not do, it is tried with one joint turned, and the pose is told. Not counted: a plug's own cable tie; and whether an eye sees the plug.
"""

from __future__ import annotations

import math
import re
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(REPO / "CAD"), str(REPO / "arm"), str(REPO / "Hardware" / "cables")]
import fit  # noqa: E402
import harness  # noqa: E402
import manual  # noqa: E402
import solids  # noqa: E402
import ways_out  # noqa: E402
from workers import side_by_side  # noqa: E402

BOARDS = ("T board, base", "T board, shoulder", "T board, elbow", "control board", "forearm board")
#        how far it sits in its socket, how far it then stands out, how far its wires go on before they bend; its height; its width beyond the outer pins' middles
PLUG = {"GH": (4.5, 2.8, 5.0, 4.0, 4.5, 1.25), "SH": (3.5, 2.5, 4.0, 2.7, 3.0, 1.0), "Mini-Fit": (10.0, 12.0, 8.0, 9.4, 5.4, 4.2)}
USB = (12.4, 6.5, 6.5, 25.0, 12.0, 14.0)            # mm: a plug's width and thickness, how far it goes in, its grip, its cable's bend, and the length of an angled one
FINGERS = ((22.0, 0.0, 45.0), (75.0, 45.0, 110.0))   # mm: how thick, from and to where behind the plug
PLIERS = ((4.0, 0.0, 15.0), (9.0, 15.0, 70.0), (18.0, 70.0, 130.0), (75.0, 130.0, 190.0))
LONG_KEY, KEY = ((6.0, 0.0, 100.0), (32.0, 100.0, 180.0)), {"M3": (3.0, 18.0, 56.0), "M4": (3.5, 20.0, 63.0)}         # an ordinary key: how thick, its short arm, its long one (ISO 2936)
TRIED = [{}] + [{f"J{k}": float(a)} for k, turns in ((1, (90, -90, 135, -135)), (2, (45, 90, -45)), (3, (60, 90, -60, -90)), (4, (90, -90)), (5, (60, -60, 90, -90))) for a in turns]
LOOSE = ("temperature sensor 1, base", "temperature sensor 1, shoulder")
unit = lambda v: np.array(v, float) / np.linalg.norm(v)


@lru_cache
def sockets(board):
    """[(its number, what it is for, "GH", "SH", "Mini-Fit", "M3", "M4" or "USB", its pins, the middle of its mouth or of its screw, the way out, square off the board)]"""
    name, at, r = harness.outlines()[board]["board"][:3]
    at, r = np.array(at), np.array(r)
    text = (REPO / "Hardware" / "boards" / name / f"{name}.kicad_pcb").read_text(encoding="utf-8")
    zero, up, out = np.array([float(v) for v in re.search(r"\(aux_axis_origin ([-\d.]+) ([-\d.]+)\)", text).groups()]), r @ np.array([0, 0, 1.0]), []
    for full, body in re.findall(r'\n\t\(footprint "([^"]+)"(.*?)\n\t\)', text, re.S):
        ref, what = (re.search(rf'"{k}" "([^"]*)"', body)[1] for k in ("Reference", "Value"))
        if not (re.fullmatch(r"J\d+", ref) or "RP2350" in full):
            continue
        x, y, *a = [float(v) for v in re.search(r"\n\t\t\(at ([-\d. ]+)\)", body)[1].split()]
        a = math.radians(a[0] if a else 0.0)
        there = lambda u, v, h: at + r @ np.array([x - zero[0] + u * math.cos(a) + v * math.sin(a), -(y - zero[1] - u * math.sin(a) + v * math.cos(a)), 1.6 + h])
        way = unit(there(0, 1, 0) - there(0, 0, 0))
        edge = [(float(u), float(v)) for k in re.findall(r"\(fp_(?:line|rect|poly)(.*?)\n\t\t\)", body, re.S) if 'Fab"' in k for u, v in re.findall(r"\((?:start|end|xy) ([-\d.]+) ([-\d.]+)\)", k)]
        pins = len(set(re.findall(r'\(pad "(\d+)"', body)))
        if "RP2350" in full:
            out.append((f"USB of {ref}", "its processor", "USB", 0, there(0, -12.8, 7.68 if "on_two_strips" in body else 5.14 if "on_pins" in full else 2.6), -way, up))
        elif "Vertical" in full:
            out.append((ref, what, "SH", pins, there(0, 0, 4.4), up, way))
        elif "JST" in full:
            out.append((ref, what, "GH" if "_GH_" in full else "SH", pins, there(0, max(v for _, v in edge), 2.15 if "_GH_" in full else 1.5), way, up))
        elif "Mini-Fit" in full:
            us, vs = zip(*edge)
            out.append((ref, what, "Mini-Fit", pins, there((min(us) + max(us)) / 2, min(vs), 5.0), -way, up))
        elif "Terminal" in full:
            out.append((ref, what, full[-2:], 1, there(0, 0, 6.0), up, way))
    return sorted(out, key=lambda s: (s[2] == "USB", int(re.search(r"\d+", s[0])[0])))


def rods(at, way, tool):
    return [solids.cylinder(at + a * way, at + b * way, d) for d, a, b in tool]


def directions(way, up):
    """From behind it to either side, and on up to square above the board."""
    side, out = np.cross(up, way), []
    for tilt in range(0, 91, 15):
        for aside in (0, 20, -20, 40, -40, 60, -60, 75, -75, 90, -90):
            d = unit(math.cos(math.radians(aside)) * (math.cos(math.radians(tilt)) * way + math.sin(math.radians(tilt)) * up) + math.sin(math.radians(aside)) * side)
            out.append(d)
    out += [unit(math.cos(math.radians(t)) * way - math.sin(math.radians(t)) * up) for t in (15, 30)]
    return out


def ways(socket):
    """What has to be free: [(how it is reached, what has to be free in any case, [one of these too])], the easiest first."""
    ref, _, kind, pins, at, way, up = socket
    side = np.cross(up, way)
    if kind in ("M3", "M4"):
        d, short, long = KEY[kind]
        flat = lambda turn: math.cos(math.radians(turn)) * side + math.sin(math.radians(turn)) * up
        return [("long key", [], [rods(at, way, LONG_KEY)]), ("key", [], [[solids.cylinder(at, at + long * way, d)]]),
                ("key's short end", [solids.cylinder(at, at + short * way, d)], [[s for k in range(0, 61, 15) for s in rods(at + short * way, flat(turn + k), ((d, 0.0, long), (16.0, long - 15, long + 70)))] for turn in range(0, 360, 15)])]
    if kind == "USB":
        wide, thick, deep, grip, bend, short = USB
        straight = solids.block(at + way * (deep + grip + bend + .2) / 2, np.array([side, up, way]), [wide, thick, deep + grip + bend])
        angled = [solids.block(at + way * (deep + short + .2) / 2, np.array([side, up, way]), [wide, thick, deep + short]), solids.block(at + way * (deep + short / 2) + up * 14, np.array([side, up, way]), [wide, 28.0, short])]
        back = lambda far: [rods(at + way * far, d, FINGERS) for d in directions(way, up)]
        return [("fingers", [straight], back(deep + grip / 2)), ("fingers, an angled plug", angled, [rods(at + way * (deep + short / 2) + up * 14, d, FINGERS) for d in directions(way, up)])]
    deep, stands, on, high, more, pitch = PLUG[kind]
    wide = more + pitch * ((pins // 2 if kind == "Mini-Fit" else pins) - 1)
    goes = solids.block(at + way * (deep + stands + on + .2) / 2, np.array([side, up, way]), [wide, high, deep + stands + on])
    return [("fingers", [goes], [rods(at + way * stands, d, FINGERS) for d in directions(way, up)]), ("pliers", [goes], [rods(at + way * stands, d, PLIERS) for d in directions(way, up)])]


@lru_cache(maxsize=4)
def there(link, pose):
    """Everything on the arm but wires, rooms that are kept for something and a plug's own tie, seen from one link: [(name, solid, its box)]"""
    pose = dict(pose)
    return [(n, s, fit._box(s)) for n in ways_out.arm()[0] if not manual.bends(n) and ", room for" not in n and not n.startswith("cable tie") and n not in LOOSE for s in manual.solid(n, manual.turned_away(n, link, pose))]


def before(socket, board, pose):
    """{how: what stands before it on the way of least trouble}, each a set of names."""
    link, out = manual.links().get(board, 0), {}
    around = there(link, tuple(sorted(pose.items())))
    for how, always, any_of in ways(socket):
        must = {n for s in always for n in fit.hits(s, around)}
        best = None
        for tool in any_of:
            now = set(must)
            for s in tool:
                now |= set(fit.hits(s, around))
                if best is not None and ways_out.cost(now) >= ways_out.cost(best):
                    break
            else:
                best = now
            if best is not None and ways_out.cost(best) == ways_out.cost(must):
                break
        out[how] = best
    return out


def told(job):
    board, socket = job
    rows, own, link = [], None, manual.links().get(board, 0)
    for pose in TRIED:
        if pose and not any(min(link, on) < int(j[1]) <= max(link, on) for j in pose for r in own for on in [manual.links().get(n, 0) for n in r[4]]):
            continue                                # it turns nothing of what is in the way
        for how, names in before(socket, board, pose).items():
            rows.append((ways_out.cost(names), sum(manual.links().get(n, 0) != link for n in names), len(rows), how, sorted(names), pose))
        if not pose:
            own = list(rows)
        if min(rows)[0] < 1000 and not min(rows)[1]:
            break
    return board, socket[:4], [r[3:5] for r in own], min(rows)[3:]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    jobs = [(b, s) for b in (sys.argv[1:] or BOARDS) for s in sockets(b)]
    with side_by_side(9) as pool:
        last = None
        for board, (ref, what, kind, _), here, (how, names, pose) in pool.map(told, jobs):
            if board != last:
                print(f"\n{board}")
            last, whole = board, ways_out.arm()[1]
            say = lambda names: ", ".join(dict.fromkeys(whole.get(n, n) for n in names)) or "nothing"
            print(f"  {ref:10} {kind:8} {what[:30]:30} " + (f"{how}; first off: {say(names)}" + (f"; with {pose}" if pose else "")))
            for h, n in here:
                if h != how or pose:
                    print(f"  {'':50} {h}: {say(n)}")
            sys.stdout.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
