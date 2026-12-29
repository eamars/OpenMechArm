"""Can a hand get to every plug, lug and USB socket of our boards, and to every plug beside them, with the arm together and its skin on?

Run:  python Hardware/boards/plugs.py                    every one; some minutes
      python Hardware/boards/plugs.py "T board, base"    only those of one board; "J3" those of one joint, "in the wires" the small ones that sit in no board and no joint
      python Hardware/boards/plugs.py trial              only the two known answers

For each it looks for the way of least trouble:
  plug   it goes straight out of its socket as far as it sits in it, and its wires behind it. Then a hand comes to its back: two fingers, or a pair of long thin pliers, from behind it, from
         either side of it or from square above the board
  lug    a hex key stands on its screw: a long straight one with its handle, an ordinary one with its long arm in the screw, or with its short arm, the long one
         then turning by a sixth, until it finds its next hold, with a finger at its end
  USB    a common cable's plug, 25 mm long and 6.5 thick, goes in and its cable bends away; or an angled one, that turns away from the board after 14 mm
  joint  its plugs go straight out as far as CAD/room.py pulls them, and a hand comes from anywhere on that side: to the back of a power plug; the small ones sit flush in the joint, so
         they are drawn out by their wires, held 12 mm behind the plug. Where a hand is too thick, a flat one reaches in with two fingers. The caps and the empty plugs stay in and are not looked at
  wires  a plug between two wires, or a camera's: a hand comes to it from any side
What stands before that comes off first, by CAD/ways_out.py: a shell with all that sits in it, or a part with its own screws. Wires do not count: they are held aside,
and so are the two temperature sensors that hang free on theirs.

Before it searches, it is tried on two answers that are known; if one is wrong, it does not search:
  the watch's USB on the control board: a straight plug goes in as the module stands, and 2.54 mm lower the supply's socket refuses it, 13.5 mm in front
  the outline of every plug, as drawn: its middle in line with its socket, its length along the way out, its height square off the board

The arm stands in its zero pose. Where that does not do, it is tried with one joint turned, and the pose is told. Not counted: a plug's own cable tie; and whether an eye sees the plug.
"""

from __future__ import annotations

import math
import re
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from OCP.BRep import BRep_Tool
from OCP.TopAbs import TopAbs_VERTEX
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS

REPO = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(REPO / "CAD"), str(REPO / "arm"), str(REPO / "Hardware" / "cables")]
import fit  # noqa: E402
import harness  # noqa: E402
import manual  # noqa: E402
import solids  # noqa: E402
import ways_out  # noqa: E402
from workers import side_by_side  # noqa: E402

BOARDS = ("T board, base", "T board, shoulder", "T board, elbow", "control board", "forearm board")
JOINTS, WIRES = ("J1", "J2", "J3", "J4", "J5", "J6"), "in the wires"
LOOSELY = ("fan's plug, ", "camera plugs, ", "camera's plug, ", "plug beside the forearm board", "plug behind J6")            # and the cameras' own, whose names end so: ", USB plug"
#        how far it sits in its socket, how far it then stands out, how far its wires go on before they bend; its height; its width beyond the outer pins' middles
PLUG = {"GH": (4.5, 2.8, 5.0, 4.0, 4.5, 1.25), "SH": (3.5, 2.5, 4.0, 2.7, 3.0, 1.0), "XT30": (11.0, 13.0, 5.0, 5.6, 5.2, 5.0), "XT30 pins": (11.0, 6.8, 5.0, 5.6, 5.2, 5.0)}
USB = (12.4, 6.5, 6.5, 25.0, 12.0, 14.0)            # mm: a plug's width and thickness, how far it goes in, its grip, its cable's bend, and the length of an angled one
FINGERS = ((22.0, 0.0, 45.0), (75.0, 45.0, 110.0))   # mm: how thick, from and to where behind the plug
FLAT = ((18.0, 0.0, 70.0), (40.0, 70.0, 150.0))
PLIERS = ((3.0, 0.0, 15.0), (7.0, 15.0, 60.0), (14.0, 60.0, 130.0), (45.0, 130.0, 190.0))          # slim ones, 200 mm long (assumed)
LONG_KEY, KEY = ((6.0, 0.0, 100.0), (32.0, 100.0, 180.0)), {"M3": (3.0, 18.0, 56.0), "M4": (3.5, 20.0, 63.0)}         # an ordinary key: how thick, its short arm, its long one (ISO 2936)
TRIED = [{}] + [{f"J{k}": float(a)} for k, turns in ((1, (90, -90, 135, -135)), (2, (45, 90, -45)), (3, (60, 90, -60, -90)), (4, (90, -90)), (5, (60, -60, 90, -90))) for a in turns]
LOOSE = ("temperature sensor 1, base", "temperature sensor 1, shoulder")
unit = lambda v: np.array(v, float) / np.linalg.norm(v)


@lru_cache
def sockets(board):
    """[(its number, what it is for, "GH", "SH", "XT30", "XT30 pins" where the plug has the bare pins, "M3", "M4" or "USB", its pins, the middle of its mouth or of its screw, the way out, square off the board)]"""
    if board in JOINTS:
        return [(n, "", "joint", 0, s["at"] + s["out"] * s["size"][2] / 2, s["out"], s["axes"][:, 0]) for n, s in harness.outlines().items() if n.startswith(f"{board} plug, ") and not n.endswith(", cap") and ", empty" not in n]
    if board == WIRES:
        return [(n, "", "wires", 0, s["at"], s["axes"][:, 2], s["axes"][:, 0]) for n, s in harness.outlines().items() if "at" in s and "size" in s and (n.startswith(LOOSELY) or n.endswith(", USB plug"))]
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
            out.append((f"USB of {ref}", "its processor", "USB", 0, there(0, -12.8, 7.68 if "on_two_strips" in body else 6.49 if "in_low_socket" in full else 5.14 if "on_pins" in full else 2.6), -way, up))
        elif "Vertical" in full:
            out.append((ref, what, "GH", pins, there(0, 0, 4.2), up, way) if "_GH_" in full else (ref, what, "SH", pins, there(0, 0, 4.4), up, way))
        elif "JST" in full:
            out.append((ref, what, "GH" if "_GH_" in full else "SH", pins, there(0, max(v for _, v in edge), 2.15 if "_GH_" in full else 1.5), way, up))
        elif "XT30UPB" in full or "XT30AW" in full:
            out.append((ref, what, "XT30 pins" if "-F" in full else "XT30", pins, there(0, 0, 9.4 if "-F" in full else 10.7), up, way))
        elif "XT30" in full:
            out.append((ref, what, "XT30 pins" if "PW-F" in full else "XT30", pins, there(0, min(v for _, v in edge), 3.55), -way, up))
        elif "Terminal" in full:
            out.append((ref, what, full[-2:], 1, there(0, 0, 6.0), up, way))
    return sorted(out, key=lambda s: (s[2] == "USB", int(re.search(r"\d+", s[0])[0])))


def cost(names):
    """As CAD/ways_out.py has it, but a part that holds wires or carries a board stays on rather than the skin."""
    whole = ways_out.arm()[1]
    return ways_out.cost(names) + 4 * sum("skin" not in whole.get(n, n) for n in names)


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


def around_it(way, up, far=90):
    """From behind it on every side, to square beside it; or, up to 180 degrees, from everywhere."""
    side = np.cross(up, way)
    return [unit(math.cos(math.radians(t)) * way + math.sin(math.radians(t)) * (math.cos(math.radians(a)) * up + math.sin(math.radians(a)) * side)) for t in range(0, far + 1, 15) for a in (range(0, 360, 30) if t % 180 else (0,))]


def ways(socket):
    """What has to be free: [(how it is reached, what has to be free in any case, [one of these too])], the easiest first."""
    ref, _, kind, pins, at, way, up = socket
    side = np.cross(up, way)
    if kind in ("joint", "wires"):
        s = harness.outlines()[ref]
        goes = [solids.block(at + way * (s["pull"] + 5.2) / 2, s["axes"], [*s["size"][:2], s["pull"] + 5.0])] if kind == "joint" else []
        held = at + way * (0 if not goes else 1.0 if ", power" in ref else 12.0)
        return [(how, goes, [rods(held, d, tool) for d in around_it(way, up, 90 if goes else 180)]) for how, tool in (("fingers", FINGERS), ("flat hand", FLAT), ("pliers", PLIERS))]
    if kind in ("M3", "M4"):
        d, short, long = KEY[kind]
        flat = lambda turn: math.cos(math.radians(turn)) * side + math.sin(math.radians(turn)) * up
        return [("long key", [], [rods(at, way, LONG_KEY)]), ("key", [], [[solids.cylinder(at, at + long * way, d)]]),
                ("key's short end", [solids.cylinder(at, at + short * way, d)], [[s for k in range(0, 61, 15) for s in rods(at + short * way, flat(turn + k), ((d, 0.0, long), (16.0, long - 15, long + 70)))] for turn in range(0, 360, 15)])]
    if kind == "USB":
        wide, thick, deep, grip, bend, short = USB
        straight = solids.block(at + way * (deep + grip + bend + .2) / 2, np.column_stack([side, up, way]), [wide, thick, deep + grip + bend])
        angled = [solids.block(at + way * (deep + short + .2) / 2, np.column_stack([side, up, way]), [wide, thick, deep + short]), solids.block(at + way * (deep + short / 2) + up * 14, np.column_stack([side, up, way]), [wide, 28.0, short])]
        back = lambda far: [rods(at + way * far, d, FINGERS) for d in directions(way, up)]
        return [("fingers", [straight], back(deep + grip / 2)), ("fingers, an angled plug", angled, [rods(at + way * (deep + short / 2) + up * 14, d, FINGERS) for d in directions(way, up)])]
    deep, stands, on, high, more, pitch = PLUG[kind]
    wide = more + pitch * (pins - 1)
    goes = solids.block(at + way * (deep + stands + on + .2) / 2, np.column_stack([side, up, way]), [wide, high, deep + stands + on])
    return [(how, [goes], [rods(at + way * stands, d, tool) for d in directions(way, up)]) for how, tool in (("fingers", FINGERS), ("flat hand", FLAT), ("pliers", PLIERS))]


@lru_cache(maxsize=4)
def there(link, pose):
    """Everything on the arm but wires, rooms that are kept for something and a plug's own tie, seen from one link: [(name, solid, its box)]"""
    pose = dict(pose)
    return [(n, s, fit._box(s)) for n in ways_out.arm()[0] if not manual.bends(n) and ", room for" not in n and not n.startswith("cable tie") and n not in LOOSE for s in manual.solid(n, manual.turned_away(n, link, pose))]


def before(socket, board, pose):
    """{how: what stands before it on the way of least trouble}, each a set of names."""
    link, out = manual.links().get(socket[0] if board in (*JOINTS, WIRES) else board, 0), {}
    around = [x for x in there(link, tuple(sorted(pose.items()))) if x[0] != socket[0]]
    for how, always, any_of in ways(socket):
        must = {n for s in always for n in fit.hits(s, around)} - ({board} if board in JOINTS else set())          # a joint's plugs sit in it, and it is drawn without their sockets
        best = None
        for tool in any_of:
            now = set(must)
            for s in tool:
                now |= set(fit.hits(s, around))
                if best is not None and cost(now) >= cost(best):
                    break
            else:
                best = now
            if best is not None and cost(best) == cost(must):
                break
        out[how] = best
    return out


def told(job):
    board, socket = job
    rows, own, link = [], None, manual.links().get(socket[0] if board in (*JOINTS, WIRES) else board, 0)
    bench = board == "control board"            # nothing has to come off there, if the base joint is turned out of the way
    for pose in TRIED[:5] if bench else TRIED:
        if pose and not bench and not any(min(link, on) < int(j[1]) <= max(link, on) for j in pose for r in own for on in [manual.links().get(n, 0) for n in r[4]]):
            continue                                # it turns nothing of what is in the way
        for how, names in before(socket, board, pose).items():
            rows.append((cost(names), sum(manual.links().get(n, 0) != link for n in names), len(rows), how, sorted(names), pose))
        if not pose:
            own = list(rows)
        if min(rows)[0] == 0 or min(rows)[0] < 1000 and not min(rows)[1] and not bench:
            break
    return board, socket[:4], [r[3:5] for r in own], min(rows)[3:]


def corners(shape):
    out, e = [], TopExp_Explorer(shape, TopAbs_VERTEX)
    while e.More():
        q = BRep_Tool.Pnt_s(TopoDS.Vertex(e.Current()))
        out.append((q.X(), q.Y(), q.Z()))
        e.Next()
    return np.array(out)


def of_the_board(shapes, board):
    """How much of the board itself each of these goes through, mm3."""
    own = [(s, fit._box(s)) for s in manual.solid(board)]
    return [round(sum(solids.common(q, s) for s, b in own if not b.IsOut(fit._box(q))), 1) for q in shapes]


def trial(which):
    """What is wrong with one of the known answers: a list of sentences."""
    wrong = []
    if which == "watch":
        ref, what, kind, pins, at, way, up = next(s for s in sockets("control board") if s[0] == "USB of U3")
        lower = (ref, what, kind, pins, at - 2.54 * up, way, up)
        wrong = [] if not before(next(s for s in sockets("control board") if s[0] == ref), "control board", {})["fingers"] else ["the watch's plug does not go in as its module stands"]
        if "control board" not in before(lower, "control board", {})["fingers"]:
            wrong.append("the watch's plug goes in with its module 2.54 mm lower")
        side, (wide, thick) = np.cross(up, way), USB[:2]
        first = next((far for far in np.arange(1, 30, .5) if of_the_board([solids.block(at - 2.54 * up + way * (far + .2) / 2, np.column_stack([side, up, way]), [wide, thick, far])], "control board")[0] > .1), None)
        return wrong + ([] if first and 13 <= first <= 14.5 else [f"lower, it meets the board {first} mm in front, not 13.5"])
    for board in (*BOARDS, *JOINTS):
        for s in sockets(board):
            ref, _, kind, pins, at, way, up = s
            if kind in ("M3", "M4"):
                continue
            side, there_ = np.cross(up, way), corners(ways(s)[0][1][0]) - at
            wide, high, long = ([(there_ @ d).min(), (there_ @ d).max()] for d in (side, up, way))
            if kind == "joint":
                asked = harness.outlines()[ref]
                asked = [asked["size"][1], asked["size"][0], asked["pull"] + 5.0]
            elif kind == "USB":
                asked = [USB[0], USB[1], sum(USB[2:5])]
            else:
                asked = [PLUG[kind][4] + PLUG[kind][5] * (pins - 1), PLUG[kind][3], sum(PLUG[kind][:3])]
            if max(abs(b - a - n) for (a, b), n in zip((wide, high, long), asked)) > .05 or max(abs(sum(wide)), abs(sum(high))) > .05 or not 0 <= long[0] < .2:
                wrong.append(f"{board}, {ref}: its outline is not as it was asked")
    return wrong


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    jobs = [] if sys.argv[1:] == ["trial"] else [(b, s) for b in (sys.argv[1:] or (*BOARDS, *JOINTS, WIRES)) for s in sockets(b)]
    with side_by_side(9) as pool:
        wrong = [w for found in pool.map(trial, ("watch", "outlines")) for w in found]
        print("Known answers: " + ("; ".join(wrong) or "both right"))
        if wrong or sys.argv[1:] == ["trial"]:
            return len(wrong) > 0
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
