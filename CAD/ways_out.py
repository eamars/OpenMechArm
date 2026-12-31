"""What comes off first when one thing is taken out of the finished arm: arm/order.toml read backwards (docs/developments_plans/ADR-009-repair).

Run:  python CAD/ways_out.py                               everything that wears or may fail, about ten minutes
      python CAD/ways_out.py "forearm board" "J5"          only these. "beyond J5": all that J5 carries, as one piece; "wrist": the same with J4 and the forearm's end wall

A thing leaves along the way it came, or straight along one of the arm's axes, or lifted a little and then along another, whichever has the least before it. What it meets within 120 mm comes off
first, and so on; a part of the frame comes off with all that it carries. Each of its screws needs a straight key: 56 mm of it past everything, 150 mm past the skin. The arm stands in its zero pose,
but where the skin's own steps have it turned and where TURNED has it.

Not counted: cable ties, glue, solder, sensors that are only glued, and wires that are held aside. "Stuck": no way was found past this part of the frame. That can be this search's fault, as it turns nothing.
"""

import re
import sys
from concurrent.futures import as_completed
from functools import lru_cache

import numpy as np

import fit
import harness
import manual
import order
import solids

sys.path.append(str(solids.REPO / "arm"))
from workers import side_by_side  # noqa: E402

GONE = 120.0                    # mm out of its place: from there a hand has it
STEPS = (1, 3, 6, 10, 15, 21, 28, 36, 45, 55, 66, 78, 90, 105, 120, 150, 200)
LONG_KEY = 150.0                # past the skin: under it a short key may fit, but no hand. Not asked where AFTER says what is off
FRAME = {"base plate", "base top", "shoulder bracket", "upper arm", "forearm", "forearm end wall", "wrist bracket 1", "wrist bracket 2", "tool flange", *(f"J{k}" for k in range(1, 7))}
OUTPUT = {"J1": "shoulder bracket to base joint", "J2": "upper arm to shoulder joint", "J3": "forearm to elbow joint", "J4": "wrist bracket 1 to J4", "J5": "wrist bracket 2 to J5", "J6": "tool flange to J6"}
RING = {"J1": "base joint to top plate", "J2": "shoulder joint to bracket", "J3": "elbow joint to upper arm", "J4": "J4 to end wall", "J5": "J5 to wrist bracket 1", "J6": "J6 to wrist bracket 2"}
WHOLE = {"wrist": "end wall to forearm", "top of the base": "top plate to posts"}
CARRIED = {"base top": "top of the base", "shoulder bracket": "beyond J1", "upper arm": "beyond J2", "forearm": "beyond J3", "forearm end wall": "wrist", "wrist bracket 1": "beyond J4", "wrist bracket 2": "beyond J5", "tool flange": "beyond J6",
           **{f"lock pad {k}": "beyond J6" for k in (1, 2, 3)}, **{f"lock ring, magnet {k}": "lock ring" for k in (1, 2, 3)}}
CABLES_END = {"lock ring's switch": "lock switch", **{f"sensors, {on}": f"temperature sensor 1, {on}" for on in ("base", "shoulder", "upper arm", "forearm")}}      # names of arm/cables.toml that no thing has
TURNED = {"beyond J4": [{"J5": 60.0}, {"J5": -60.0}], "wire strap, wrist bracket 1": [{}, {"J5": 45.0}, {"J5": -45.0}, {"J5": 90.0}, {"J5": -90.0}]}         # J5 turned aside for the keys: a screw is reached if it is in one of these poses
LIFTS = (5.0, 12.0, 25.0)       # mm that a thing is lifted first, off its seat, where it does not get away straight
OWN = {"lock ring": "tool flange to J6", "stop ring 1": "base turn's stop in the top plate", "stop ring 2": "shoulder's stops in the bracket", "stop ring 4": "elbow's stop in the upper arm"}
AFTER = {"skin, wrist 1, body": ["skin, wrist 1, cap"], "skin, wrist 1, seam": ["skin, wrist 1, cap"],       # what else is first: its screws are reached past the motor, with the cap off;
         "skin, base, back": ["skin, base, corner"], "front piece of the base's skin": ["skin, base, back"],      # the corner laps over the cover, whose screws hold it to the front;
         "T board, base": ["front piece of the base's skin"], "T board, shoulder": ["shell of the shoulder's skin"],      # and a board's plugs and screws are under its shell
         "T board, elbow": ["body of the upper arm's skin"], "forearm board": ["deep shell of the forearm's skin"]}
STANDS = {"T board, base": "board tray", "control board": "control board, standoff"}       # boards whose screws the parts list books under what they stand on
NOT_ON = ("gripper", "hotend", "touch probe", "tool plate", "pad board", "fixed camera", "front camera", "power box", "emergency stop", "hold-to-run", "controller")
SERVED = ["shell of the shoulder's skin", "body of the upper arm's skin", "deep shell of the forearm's skin", "skin, base, corner", "skin, base, back", "front piece of the base's skin", "contact block", "lock switch", "lock ring",
          "T board, base", "T board, shoulder", "T board, elbow", "forearm board", "control board", "camera, wired",
          "stop ring 1", "stop ring 2", "stop ring 4", "wrist", *(f"{b}J{k}" for k in range(6, 0, -1) for b in ("beyond ", ""))]
AXES = [[s * GONE if i == k else 0.0 for i in range(3)] for k in range(3) for s in (1, -1)]


@lru_cache
def arm():
    """What is on the finished arm without a tool: its names; the piece each comes off with, a skin's shell with all that sits in it; and each piece's way in and pose there."""
    known, apart, whole, way, pose = (*fit.everything()[0], *order.skin()), {}, {}, {}, {}
    there = {s["name"] for s, _ in solids.bought(manual.FITTED)} | set(solids.parts()) | set(solids.joints()) | set(order.skin())
    for step in order.steps():
        unit = apart.setdefault(step.get("apart", "arm"), [])
        new = [n for n in order._names(step, known) if n in there and manual.solid(n) and ", room for" not in n]
        for t in step.get("takes", []):
            its = apart.pop(t)
            unit += its
            if "skin" in t:
                whole |= dict.fromkeys(its, t)
                new = [*new, t]
        for n in new:
            whole.setdefault(n, n)
            if k := order.like(n, step.get("way", {})):
                way.setdefault(n, step["way"][k])
            if "skin" in n:
                pose.setdefault(n, step.get("pose", {}))
        unit += [n for n in new if n in there]
    return [n for n in apart["arm"] if not n.startswith(NOT_ON)], whole, way, pose


def members(piece):
    names, whole, _, _ = arm()
    if piece == "top of the base":
        return [n for n in names if n == "base top" or n == "J1" or n.startswith("J1 plug")]
    if piece in WHOLE:
        return [n for n in names if manual.links().get(n, 0) >= 4 or n in ("J4", "forearm end wall") or n.startswith("J4 plug")]
    if piece.startswith("beyond "):
        return [n for n in names if manual.links().get(n, 0) >= int(piece[-1]) and n != piece[-2:]]
    return [n for n in names if whole[n] == piece or n.startswith((piece + ", parts on", piece + ", lens", piece + ", USB", piece + ", lever"))]


def screws(piece):
    """The groups of screws that hold it: [(how many, thread, [(under the head, the way in)])]."""
    group, mine = (OUTPUT.get(piece[-2:]) if piece.startswith("beyond ") else RING.get(piece) or WHOLE.get(piece) or OWN.get(piece)), set(members(piece))
    out = []
    for name, g in manual.screws().items():
        holds = g.get("holds") or "-"
        if name == group or not group and ({holds, re.sub(r", (ear \d|foot)$", "", holds)} & mine or holds.startswith(STANDS.get(piece, "none"))):
            rods = [(np.array(g["rods"][i][0]), np.array(g["rods"][i][1])) for i in range(0, len(g["rods"]), 2)]
            out.append((len(rods), g["rods"][0][2], [(a, (b - a) / np.linalg.norm(b - a)) for a, b in rods]))
    return out


def count(piece):
    """How many screws come out with it, those too that no drawing has as a rod."""
    if piece in RING or piece in WHOLE or piece in OWN or piece.startswith("beyond "):
        return sum(n for n, _, _ in screws(piece))
    import fasteners
    mine = set(members(piece))
    return sum(n for *_, n, _, thing in fasteners.listed() if not thing.startswith(("light ", "fan, ")) and ({thing, re.sub(r", (ear \d|foot)$", "", thing)} & mine or thing.startswith(STANDS.get(piece, "none"))))


def left(piece, off):
    """What is still on the arm then, without the piece itself."""
    gone = {n for p in (*off, piece) for n in members(p)}
    return [n for n in arm()[0] if n not in gone and not manual.bends(n)]


def before_its_keys(piece, off):
    """What stands before the keys of its screws: name -> before how many."""
    names = left(piece, off)
    if piece in WHOLE or piece.startswith("beyond "):          # what it carries itself can be before its keys
        gone = {n for p in off for n in members(p)}
        names = [n for n in arm()[0] if n not in gone and not manual.bends(n)]
    best = {}
    for pose in TURNED.get(piece, [{}]):
        there = [(n, s, fit._box(s)) for n in names for s in manual.solid(n, manual.turned_away(n, manual.links().get(members(piece)[0], 0), pose))]
        skin = [t for t in there if t[0] in order.skin()] if piece not in AFTER else []
        for g, (_, d, places) in enumerate(screws(piece)):
            for i, (at, into) in enumerate(places):
                top, key = at - (d + .1) * into, manual.KEYS.get(d, 2.5)
                now = {*fit.hits(solids.cylinder(top, top - fit.KEY_ARM[5.5] * into, key), there), *fit.hits(solids.cylinder(top, top - LONG_KEY * into, key), skin)}
                if (g, i) not in best or cost(now) < cost(best[g, i]):
                    best[g, i] = now
    met = {}
    for n in (n for now in best.values() for n in now):
        met[n] = met.get(n, 0) + 1
    return met


def cost(names):
    """How much it is to have these off first: a part of the frame outweighs everything."""
    whole = arm()[1]
    return sum(1000 if n in FRAME else 5 if "skin" in n else 3 for n in {whole.get(n, n) for n in names})


def on_its_way(mine, way, others, pose, enough):
    """All that a piece meets on its way out; no further than until it costs more than another way does."""
    out = set()
    for name in mine:
        if manual.bends(name) or not manual.solid(name):
            continue
        pieces, boxes, stands = manual.solid(name), manual.boxes(name), [(n, manual.turned_away(n, manual.links().get(name, 0), pose)) for n in others]
        theirs = np.concatenate([np.empty((0, 6)), *[manual.boxes(*o) for o in stands]])
        whose = [(n, s, (n, k, at)) for n, at in stands for k, s in enumerate(manual.solid(n, at))]

        def shared(off):
            near = (boxes[:, None, :3] + off < theirs[None, :, 3:]).all(2) & (boxes[:, None, 3:] + off > theirs[None, :, :3]).all(2)
            return {(i, k): solids.common(solids.moved(pieces[i], tuple(off)) if off.any() else pieces[i], whose[k][1])
                    for i, k in zip(*np.nonzero(near)) if whose[k][0] not in out and not manual.free_of((name, i), whose[k][2], off)}
        sits, off, gone, legs = shared(np.zeros(3)), np.zeros(3), 0.0, manual.legs(way)
        for i, leg in enumerate(legs, 1):
            long = np.linalg.norm(leg)
            end = max(long, GONE - gone) if i == len(legs) else long
            for far in [s for s in STEPS if s < end] + [end]:
                out |= {whose[k][0] for (p, k), v in shared(off + far * leg / long).items() if v > sits.get((p, k), 0) + .5}
                if cost(out) >= enough:
                    return out
            off, gone = off + leg, gone + long
    return out


def take_out(piece, off=None, busy=()):
    """The pieces in the order in which they come off, the wanted one last; and what is stuck."""
    _, whole, ways, poses = arm()
    off, stuck = [] if off is None else off, []
    if piece in off or piece in busy:
        return off, stuck
    busy, met = (*busy, piece), None

    def first(n, why):
        by, gone = CARRIED.get(n) or whole.get(n, n), {m for p in off for m in members(p)}
        if n in gone or members(piece) and gone.issuperset(members(piece)):
            return
        if by in busy or n == "base plate":
            stuck.extend([f"{n} {why}"] if n in FRAME else [])
        else:
            stuck.extend(take_out(by, off, busy)[1])
    for n in AFTER.get(piece, ()):
        first(n, f"over {piece}")
    keys = before_its_keys(piece, off)
    for n in sorted(keys, key=lambda n: (-keys[n], n)):
        first(n, f"before {keys[n]} of the {sum(k for k, _, _ in screws(piece))} screws of {piece}")
    mine, others = [n for n in members(piece) if n not in {m for p in off for m in members(p)}], left(piece, off)
    straight = [ways[piece]] if piece in ways and "skin" in piece else [*([ways[piece]] if piece in ways else []), *AXES]
    ups = {tuple(np.round(-into).tolist()) for _, _, places in screws(piece) for _, into in places} or {tuple(np.divide(a, GONE).tolist()) for a in AXES}
    lifted = [[(np.array(a) * up).tolist(), b] for up in LIFTS for a in ups for b in AXES if np.dot(a, b) == 0] if len(straight) > 1 else []
    for way in [*straight, *lifted]:
        now = on_its_way(mine, way, others, poses.get(piece, {}), np.inf if met is None else cost(met))
        if met is None or cost(now) < cost(met):
            met = now
        if not met:
            break
    for n in sorted(met):
        first(n, f"in the way of {piece}")
    if piece not in off:
        off.append(piece)
    return off, stuck


def plugs(off):
    """The cables that are parted for it: [(cable, where)]. Each at one end, at the thing that stays if it has fewer sockets there."""
    mine = {n for p in off for n in members(p)}
    mine |= {c for c, n in CABLES_END.items() if n in mine}
    out = {}
    for name, c in harness.harness().items():
        ends = [harness.owner(str(e)) in mine or str(e) in mine for e in c["ends"]]
        if ends[0] != ends[1] and "bench" not in str(c["ends"]) and not any(str(e).startswith(NOT_ON) or "arm off it" in str(e) for e in c["ends"] if str(e) != "power box"):
            out.setdefault(str(c["ends"][ends.index(True)]), []).append(name)
    return out


def told(piece):
    off, stuck = take_out(piece)
    return piece, [(p, count(p)) for p in off], sorted(set(stuck)), plugs(off)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    wanted = sys.argv[1:] or SERVED
    with side_by_side(9) as pool:
        done = {}
        for f in as_completed([pool.submit(told, p) for p in wanted]):
            piece, off, stuck, parted = f.result()
            done[piece] = 1
            print(f"\n{piece}: {len(off)} pieces, {sum(n for _, n in off)} screws, {sum(len(v) for v in parted.values())} cables parted")
            print("   off, in this order: " + ", ".join(f"{p} ({n})" for p, n in off))
            print("   cables: " + ("; ".join(f"at {t}: {', '.join(v)}" for t, v in parted.items()) or "none"))
            if stuck:
                print("   STUCK: " + "; ".join(stuck))
            sys.stdout.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
