"""Is the arm wired so that nothing overheats, sags, jams a bore or breaks? From the wire list in arm/wiring.toml and the
bundles' routes in arm/bought.toml.

Run:  python arm/wiring.py          the checks, one line each
      python arm/wiring.py list     every wire: thickness, from where to where, fuse, plugs, length to cut

Looked at: that no line, fuse, end resistor or earth tie is missing and every joint is served; fuses against wires and plugs; heat;
voltage at the last joint; a short to the metal; braking against the supply; how full each bore is; how tightly each bundle
bends; what holds it; and what turning each joint through its full travel does to the finest copper strands. Hand sums: the
turning is good to a factor of ten at best, so the twist test on the bench decides (docs/electrics.md).

What each cable joins, and what a plug does in a wrong socket: arm/cables.py.
"""

from __future__ import annotations

import math
import re
import sys
import tomllib
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.append(str(HERE))
STRETCHES = ("bench", "J1", "J2", "J3", "J4", "J5", "J6")
STARTS = dict(zip(STRETCHES, ("power box", "J1", "J2", "J3", "forearm board", "J5", "J6")))
ENDS = dict(zip(STRETCHES, ("J1", "J2", "J3", "forearm board", "J5", "J6", "contact block")))
BACK = {"J1": "bench", "J2": "J1", "J3": "J2", "J4": "J4", "J5": "J4", "J6": "J5"}     # the stretch that comes to each joint's back

COPPER, SKIN = 8.96e-3, {"silicone": 1.2e-3, "teflon": 2.15e-3}     # g/mm³
PACKED = 1.15                       # a loose bundle's thickness over the square root of the sum of the wires' squares
FULL = .45                          # of a bore. 40 % is the rule for pulling wires through long pipes; ours are straight and 60 to 90 mm
CARRIES, HOLDS = .75, 1.35          # a blade fuse: share of its rating for good; what it may let through for half an hour (Littelfuse)
ROOM, CLAMPS, SKINS = 60.0, 95.0, 180.0     # °C: under a warm cover (EYOU's limit for its joints); printed clamps for good; the wires' skins
                                            # until a fuse blows (both take 200)
COOLS = 1e-5                        # W/mm²·K from a bundle to still air (assumed)
TURNS, SLACK = 4, 5.0                # turns in 100 mm, at least, for a twisted pair (assumed); more slack than this bunches up in a bore
BENDS = 2.5                         # a wire bends no tighter than this many times its thickness
WANTED = 5000                       # full swings, stop to stop and back: 14 a day for a year. Our jobs turn no joint through more than
                                    # half its travel, which lasts five to ten times as long
SOFT_COPPER = (3.5 * 220 / 115000, 1.2 ** .6)      # Manson's rule for fatigue: strength over stiffness, and how far it draws out
LAY = 14.0                          # a conductor's strands go round once in this many thicknesses (assumed)
AWAY = 40.0                         # mm from the middle of a plug, or of a board's lugs, to where a drawn wire from there may start
SHORT = 4.0                         # mm that a sleeve is shorter than the way between two holds, so that no hold closes on it
BENCH_TAIL = 1800.0                 # mm from the arm's base to the terminals in the power box: 1.4 m under the bench's top to the gland in its side, the rest for the frame's beams and inside the box


def load(folder=HERE):
    return tomllib.loads((Path(folder) / "wiring.toml").read_text(encoding="utf-8"))


def lines(text, stretch=None, fitted=()):
    return [w for w in text["line"] if w.get("fitted") in (None, *fitted) and w.get("unless") not in fitted and (stretch is None or stretch in w.get("through", []))]


def colours(text, w):
    """The colours of a line's wires, in the order of their pins; none for a sleeve or a bought cable, which have their own."""
    return [] if w.get("sheathed") else w.get("colours", text["signal"][w["signal"]].get("colours", []))


def bundle(stretch, fitted=(), folder=HERE):
    """A stretch's thickness, mm, and weight, g per metre."""
    text = load(folder)
    squares = grams = 0.0
    for w in lines(text, stretch, fitted):
        k = text["kind"][w["kind"]]
        squares += w["count"] * k["outside"] ** 2
        grams += w["count"] * 1000 * (COPPER * k["copper"] + SKIN[k["skin"]] * (math.pi / 4 * k["outside"] ** 2 - k["copper"] / .75))
    return PACKED * math.sqrt(squares), grams


def runs(items):
    """Each stretch's own pieces in order: {stretch: [shape, ...]}."""
    out = {}
    for s in items:
        if s.get("stretch"):
            out.setdefault(s["stretch"], []).append(s)
    return out


def length(shapes):
    return sum(np.linalg.norm(b - a) for s in shapes for a, b in zip(s["points"], s["points"][1:]))


def corners(shapes):
    """Every bend of a run of pieces: (radius it can have, or was given, angle in rad, distance along the run, the wire lies flat)."""
    p, flat, given = [], [], []
    for s in shapes:
        for i, q in enumerate(s["points"]):
            if p and np.linalg.norm(q - p[-1]) < .5:
                flat[-1], given[-1] = flat[-1] or s["kind"] == "strip", given[-1] or (i == 0 and s.get("turn"))
            else:
                p.append(q), flat.append(s["kind"] == "strip"), given.append(i == 0 and s.get("turn"))
    legs = [b - a for a, b in zip(p, p[1:])]
    far = [np.linalg.norm(v) for v in legs]
    turn = [0.0] + [math.acos(np.clip(a @ b / (m * n), -1, 1)) for a, b, m, n in zip(legs, legs[1:], far, far[1:])] + [0.0]
    out = []
    for i in range(1, len(p) - 1):
        if turn[i] > .06:
            half = [math.tan(t / 2) for t in turn]            # the same radius for both ends of a leg
            room = min(far[k] / (half[k] + half[k + 1]) for k in (i - 1, i))
            out.append((given[i] or room, turn[i], sum(far[:i]), flat[i], p[i]))
    return out


def beside(p, hold):
    """How far points are from a hold, mm: one, or a row of them."""
    if hold["kind"] == "cylinder":
        a, b = hold["ends"]
        long = np.linalg.norm(b - a)
        s = (p - a) @ (b - a) / long
        q = np.stack([abs(s - long / 2) - long / 2, np.linalg.norm(p - a - s[..., None] * (b - a) / long, axis=-1) - hold["d"] / 2], axis=-1)
    else:
        q = np.abs((p - hold["at"]) @ hold["axes"]) - hold["size"] / 2
    return np.linalg.norm(np.maximum(q, 0), axis=-1)


def held(walk, hold, near):
    """Where along a run, from track(), a bundle of this radius touches the hold with the cross-section it has there. A hold that is still ahead along the wire does not count."""
    out, r, w = [], *(v.ravel() for v in np.meshgrid(np.linspace(0, near, 6), np.linspace(0, 2 * math.pi, 24, endpoint=False)))
    for i in np.flatnonzero(beside(np.array([p for _, p, _, _ in walk]), hold) < near):
        s, p, way, _ = walk[i]
        a = np.cross(way, np.eye(3)[np.argmin(np.abs(way))])
        a /= np.linalg.norm(a)
        if beside(p + np.outer(r * np.cos(w), a) + np.outer(r * np.sin(w), np.cross(way, a)), hold).min() < 1e-6:
            out.append(s)
    return out


def track(shapes):
    """A run in steps of half a millimetre: [(distance along it, as corners() counts, point, direction, stretch)]"""
    out, s, last = [], 0.0, shapes[0]["points"][0]
    for shape in shapes:
        s, last = s + np.linalg.norm(shape["points"][0] - last), shape["points"][-1]
        for p, q in zip(shape["points"], shape["points"][1:]):
            long = np.linalg.norm(q - p)
            n = max(2, int(long / .5))
            out += [(s + long * i / n, p + (q - p) * i / n, (q - p) / long, shape["stretch"]) for i in range(n)]
            s += long
    return out


def free_way(shapes, a, b, near):
    """The wires between two holds: (their length, [(a bend's radius, how far from the nearer hold its far end is)]), mm. The far end of a bend is
    where a turning wire rolls most."""
    behind, before = (held(track(shapes), hold, near) for hold in (a, b))
    after = [s for s in before if s > max(behind, default=math.inf)]
    if not after:
        return None
    first, last, bends = max(behind), min(after), []
    long = last - first
    for r, angle, s, _, _ in corners(shapes):
        if first < s < last:
            leg = r * math.tan(angle / 2)                   # drawn round the corner, laid along the arc
            long -= 2 * leg - r * angle
            bends.append((r, min(s - first, last - s) - leg + r * angle))
    return long, bends


def reach_of(n, fitted=(), folder=HERE):
    """How far from the middle of a joint's bundle a hold still touches it, mm."""
    return bundle(n, fitted, folder)[0] / 2 + 1.0


def strain(kind, half, free, bends):
    """% stretch each way of the finest strands, a cable's screen or a wire's own, when it turns `half` degrees each way over `free` mm."""
    core = kind["screen"] / 2 if "screen" in kind else math.sqrt(kind["copper"] / .75 / math.pi)
    turns = half / 360 / free
    lay = .5 * (2 * math.pi * core) ** 2 / (LAY * 2 * core) * turns         # its lay wound up and unwound
    own = kind["strand"] / 2 * 2 * math.pi * turns / math.sqrt(3)
    rolls = max([kind["strand"] / 2 / r * 2 * math.sin(math.radians(half) * away / free / 2) for r, away in bends], default=0.0)
    return 100 * (lay + own + rolls)


def swings(percent):
    """How many swings of this much stretch each way soft copper takes, roughly."""
    low, high = 1.0, 1e9
    for _ in range(60):
        n = math.sqrt(low * high)
        low, high = (n, high) if SOFT_COPPER[0] * n ** -.12 + SOFT_COPPER[1] * n ** -.6 > 2 * percent / 100 else (low, n)
    return low


def resists(kind, warm=70.0):
    """ohm per mm of wire at this temperature; strands are 5 % longer than the wire."""
    return 1.72e-5 * 1.05 * (1 + .00393 * (warm - 20)) / kind["copper"]


def warmth(wires, d):
    """A bundle's temperature: wires = [(kind, amps, count)], d its thickness."""
    t = ROOM
    for _ in range(40):
        t = ROOM + sum(n * a ** 2 * resists(k, t) for k, a, n in wires) / (COOLS * math.pi * d)
    return t


def shorted(earth, amps, fuse, d):
    """How hot the earth wire gets while it carries a short: amps = the least and most the supply gives, d = the bundle's thickness.
    A blade fuse holds 135 % for half an hour at most and 200 % for 5 s (Littelfuse); between and beyond, a straight line on their paper."""
    worst = 0.0
    for step in range(21):
        a = amps[0] + (amps[1] - amps[0]) * step / 20
        lasts = 1800 * (1.35 * fuse / a) ** (math.log(1800 / 5) / math.log(2 / 1.35))
        slow = earth["copper"] * 3.45e-3 / (COOLS * math.pi * d)       # s: the copper alone takes the warmth up
        worst = max(worst, CLAMPS + max(warmth([(earth, a, 1)], d) - CLAMPS, 0) * (1 - math.exp(-lasts / slow)))
    return worst


def whole(text, say):
    """Is anything missing from the list itself?"""
    fed, talked, ties = [], {"CAN": [], "safety": []}, text.get("bond", [])
    sorts = text["signal"]
    for name, s in sorts.items():
        if s.get("colours") and s["drawn"] not in s["colours"] or [t["drawn"] for t in sorts.values()].count(s["drawn"]) > 1:
            say(False, "colours", f"{name} is drawn {s['drawn']}, which is " + ("another sort's colour too" if s["drawn"] in s.get("colours", [s["drawn"]]) else "none of its wires'"))
    for w in text["line"]:
        if w.get("signal") not in sorts:
            say(False, "colours", f"{w['name']}: nobody has said what sort of signal it carries")
        elif "count" in w and not w.get("sheathed") and (len(colours(text, w)) != w["count"] or len(set(colours(text, w))) < w["count"]):
            say(False, "colours", f"{w['name']}: {w['count']} wires, and their colours are {', '.join(colours(text, w)) or 'not said'}")
    for w in text["line"]:
        name, way = w["name"], w.get("through", [])
        at = [STRETCHES.index(n) for n in way]
        if at != list(range(at[0], at[0] + len(at))) if at else False:
            say(False, "missing", f"{name} skips a stretch: {', '.join(way)}")
        if "returns" in w:
            want = 4 if name == "safety line" else 2
            for ok, what in ((w.get("fuse") in text["fuse"], "a fuse"), (w.get("plugs") or w.get("on_board"), "its plugs"),
                             (w.get("count", want) == want, f"{want} wires"), ("steady" in w and "peak" in w, "its current")):
                if not ok:
                    say(False, "missing", f"{name} has not {what}")
        elif name.startswith("CAN"):
            for ok, what in ((w["count"] == 2, "2 wires"), (w.get("turns"), "a twist"), (len(w.get("ends", [])) == 2, "a resistor at both ends"), (w.get("plugs"), "its plugs")):
                if not ok:
                    say(False, "missing", f"{name} has not {what}")
            first, last = w.get("from", STARTS[way[0]]), f"{w['calls'][-1]}'s" if w.get("calls") else ENDS[way[-1]]        # never in the tool: it may be off
            if len(w.get("ends", [])) == 2 and not (first in w["ends"][0] and last in w["ends"][1]):
                say(False, "missing", f"{name}: its two resistors belong at the {first} and at {last.replace("'s", '') if w.get('calls') else 'the ' + last}")
        elif not (w.get("earth") or w.get("weak") or "to_its_lug" in w or "USB" in name or "sleeve" in w.get("kind", "")):
            say(False, "missing", f"{name}: neither power with its return, nor CAN, nor earth")
        if w.get("turns", TURNS) < TURNS or "USB" in name and w.get("kind") == "28 AWG Teflon" and "turns" not in w:
            say(False, "missing", f"{name}: {w.get('turns', 0):g} turns in 100 mm make no twisted pair; {TURNS} at least")
        way = next(q for q in text["line"] if q["name"] == w["taps"]).get("through", []) if "taps" in w else way
        for j in w.get("feeds", []) + w.get("calls", []):
            if BACK[j] not in way:
                say(False, "missing", f"{name} does not reach {j}")
        fed += w.get("feeds", [])
        for kind in talked:
            talked[kind] += w.get("calls", []) if name.startswith(kind) else []
    for what, served in (("power", fed), ("CAN", talked["CAN"]), ("the safety line", talked["safety"])):
        wrong = [j for j in BACK if served.count(j) != 1]
        say(not wrong, "missing", f"{what}: " + (f"{', '.join(wrong)} not served once" if wrong else "reaches every joint once"))
    ways = {w["name"]: w.get("through", []) for w in text["line"]}
    for name, need in (("48 V trunk", "J3"), ("24 V tool", "J6"), ("tool present", "J6"), ("CAN C", "J3"), ("CAN tool", "J6"), ("tool's zero for its CAN", "J6"),
                       ("wrist USB, to the camera", "J6"), ("wrist camera's 5 V", "J6"), ("wrist camera's trigger", "J6"), ("earth", "J6")):
        if need not in ways.get(name, []):
            say(False, "missing", f"{name} does not reach the {ENDS[need]}")
    joined = {"earth"}
    for _ in ties:
        joined |= {n for t in ties if joined & set(t["joins"]) for n in t["joins"]}
    apart = set(text["apart"]["returns"])
    for w in text["line"]:                      # a camera's wire is the control side's, all of it, and nothing of the arm's is
        control, back = w.get("side") == "control", w.get("returns")
        if control != ("USB" in w["name"] or "camera" in w["name"]) or control and w.get("earth") or back and control != (back in apart):
            say(False, "two sides", f"{w['name']} joins them: it is on the {'control' if control else 'arm'} side" + (f" and returns by the {back}" if back else ""))
    for t in ties:
        if apart & set(t["joins"]):
            say(False, "two sides", f"the {t['at']} ties the control side to the arm: {', '.join(t['joins'])}")
    loose = sorted({w["returns"] for w in text["line"] if "returns" in w} - apart - joined)
    say(not loose and sum("earth" in t["joins"] for t in ties) == 1, "a short to the metal",
        f"not tied to earth: {', '.join(loose)}" if loose else "every return of the arm is tied to earth, and earth is joined in one place")


def check(fitted=(), folder=HERE):
    """[(passes, what was looked at, sentence)]"""
    import bought
    text, items, out = load(folder), bought.shapes(tuple(f for f in fitted if f in bought.OPTIONS), folder), []
    arm = tomllib.loads((Path(folder) / "arm.toml").read_text(encoding="utf-8"))
    catalogue = tomllib.loads((Path(folder) / "joints.toml").read_text(encoding="utf-8"))
    joints, kinds = {j["name"]: dict(j, spec=catalogue[j["model"]]) for j in arm["joint"]}, text["kind"]
    ways, names = runs(items), {s["name"]: s for s in items}
    say = lambda ok, what, more: out.append((bool(ok), what, more))

    whole(text, say)
    if not all(ok for ok, *_ in out):
        return out                                          # the rest would only repeat it
    for name, f in text["fuse"].items():
        if "carries" in f:
            say(f["carries"] <= CARRIES * f["amps"], "fuses", f"{name}: {f['carries']:g} A for good through all its lines, fuse {f['amps']:g}")
    for w in lines(text, fitted=fitted):
        if "fuse" in w:
            f = text["fuse"][w["fuse"]]["amps"]
            weakest = min((text["plug"][p] for p in w.get("plugs", [])), default=None)
            peak = max(w["peak"].values()) if isinstance(w["peak"], dict) else w["peak"]
            say(w["steady"] <= CARRIES * f and peak <= f and (weakest is None or weakest >= f), "fuses",
                f"{w['name']}: {w['steady']:g} A for good, {peak:g} at most, fuse {f:g}" + (f", plug {weakest:g}" if weakest else ""))

    for w in lines(text, fitted=fitted):
        if "over" in w:
            inside = [v for v in lines(text, fitted=fitted) if v is not w and v.get("from", STARTS.get(v.get("through", [""])[0])) == w["over"]]
            d = PACKED * math.sqrt(sum(v["count"] * kinds[v["kind"]]["outside"] ** 2 for v in inside)) + 2 * kinds[w["kind"]]["wall"]
            say(w["gland"][0] <= d <= w["gland"][1], "gland", f"{w['name']}: {', '.join(v['name'] for v in inside)}; {d:.1f} mm together, the gland grips {w['gland'][0]:g} to {w['gland'][1]:g}")

    def hot(label, wires, d):
        steady = [(kinds[w["kind"]], w.get("steady", 0.0), w["count"]) for w in wires]
        k = max(range(len(wires)), key=lambda i: text["fuse"][wires[i]["fuse"]]["amps"] if "fuse" in wires[i] else 0)
        fuse = text["fuse"][wires[k]["fuse"]]["amps"]
        good, bad = warmth(steady, d), warmth([(a, HOLDS * fuse if i == k else b, c) for i, (a, b, c) in enumerate(steady)], d)
        say(good < CLAMPS and bad < SKINS, "heat", f"{label}: {good:.0f} °C for good, at worst {bad:.0f} °C until the {wires[k]['fuse']} fuse blows")

    for n in STRETCHES:
        hot(f"stretch {n}", lines(text, n, fitted), bundle(n, fitted, folder)[0])
    for w in text["line"]:
        if "taps" in w:
            hot(w["name"], [w], PACKED * math.sqrt(w["count"]) * kinds[w["kind"]]["outside"])

    line = {w["name"]: w for w in text["line"]}
    reach = {n: length(ways.get(n, [])) + (BENCH_TAIL if n == "bench" else 0) for n in STRETCHES}
    trunk, wrist, tool, supply = line["48 V trunk"], line["48 V wrist"], line["24 V tool"], text["supply"]
    shifted = sum(trunk["peak"][n] * reach[n] for n in STRETCHES[:4]) * resists(kinds[trunk["kind"]])
    lost = 2 * shifted + 2 * wrist["peak"] * (reach["J4"] + reach["J5"]) * resists(kinds[wrist["kind"]]) + supply["diode"]
    left, (least, most) = supply["volts"] * (1 - supply["low"]) - lost, text["joint"]["volts"]
    say(left > least, "voltage", f"{left:.1f} V at the last joint at full load; EYOU wants {least} or more")
    say(shifted < 1.0, "voltage", f"the return line rises {shifted:.2f} V along the arm; CAN stands 2 V")
    drop = 2 * tool["peak"] * sum(reach[n] for n in ("J4", "J5", "J6")) * resists(kinds[tool["kind"]])
    say(drop < .05 * 24, "voltage", f"{drop:.2f} V lost on the way to a 200 W tool")
    clamp = text["brake_energy"]["clamp"]
    say(supply["volts"] * 1.1 < clamp < most and (supply["diode"] > 0 or clamp < supply["over_voltage"]), "braking",
        f"the arm's own power is burnt off at {clamp:g} V, below the joints' {most:g}" + (", and a diode keeps it off the supply" if supply["diode"] > 0 else ""))

    for feed, stretches in ((trunk, STRETCHES[:4]), (wrist, STRETCHES[4:])):
        thin = min(bundle(n, fitted, folder)[0] for n in stretches)
        hottest = shorted(kinds[line["earth"]["kind"]], supply["into_short"], text["fuse"][feed["fuse"]]["amps"], thin)
        say(hottest < SKINS, "a short to the metal", f"{feed['name']}: the earth wire reaches {hottest:.0f} °C until the {feed['fuse']} fuse blows")
    for link in ("bench", *STRETCHES[1:]):
        if not any(s["name"].startswith(("earth lug", "contact block, ear")) and s["on"] == link for s in items):
            say(False, "a short to the metal", f"no earth lug, nor the contact block's ears, on the metal that turns with {link}")

    for n in STRETCHES[1:]:
        used = sum(w["count"] * kinds[w["kind"]]["outside"] ** 2 for w in lines(text, n, fitted)) / joints[n]["spec"]["bore_d"] ** 2
        say(used <= FULL, "bores", f"{n}: {100 * used:.0f} % full")

    every = [s for n in STRETCHES for s in ways.get(n, [])]
    for s, t in zip(every, every[1:]):
        gap = np.linalg.norm(s["points"][-1] - t["points"][0])
        if gap > .5 and (s["stretch"], t["stretch"]) != ("J3", "J4"):       # both end on the forearm board
            say(False, "bends", f"{t['name']} starts {gap:.1f} mm from where {s['name']} ends")
    for n in STRETCHES:
        k = [kinds[w["kind"]]["outside"] for w in lines(text, n, fitted)]
        d, big, tight = bundle(n, fitted, folder)[0], max(k), []
        for r, angle, _, flat, p in corners(ways.get(n, [])):
            need = BENDS * big + (0 if flat else (d - big) / 2)
            tight.append((r - need, r, need, p))
        if tight:
            spare, r, need, p = min(tight, key=lambda q: q[0])
            say(spare >= 0, "bends", f"stretch {n}: tightest {r:.1f} mm at {', '.join(f'{v:.0f}' for v in p)}; it needs {need:.1f}")
        for s in ways.get(n, []):
            if s.get("turn"):       # the thick wires come up the far side of the bore and lie down over the mouth's bevelled edge
                bore, hole, bevel = s["mouth"]
                room = hole / 2 + bevel + (bore - big) / 2
                say(s["turn"] <= room, "bends", f"{s['name']}: turns with {s['turn']:g} mm; its mouth has room for {room:.1f}")

    if not fitted:
        wrong = beside_a_hold(text, every, {s["name"]: s for s in bought.shapes(("wired camera", "boards"), folder)}, folder)
        for more in wrong or ["every wire passes both holds of each joint it goes through"]:
            say(not wrong, "beside a hold", more)
    for n, (a, b) in text["bore"].items():
        found = [names.get(x) for x in (a, b)]
        if None in found:
            say(False, "turning", f"{n}: there is no {a if found[0] is None else b}")
            continue
        links = ("bench" if n == "J1" else f"J{int(n[1]) - 1}", n)
        if (found[0]["on"], found[1]["on"]) != links:
            say(False, "turning", f"{n}: its holds sit on {found[0]['on']} and {found[1]['on']}, not on {links[0]} and {links[1]}")
            continue
        free = free_way(every, *found, reach_of(n, fitted, folder))
        if free is None:
            say(False, "turning", f"{n}: the wires do not run from {a} to {b}")
            continue
        (long, bends), (low, high), laid = free, joints[n]["limit"], text["laid"]["at"][n]
        half = max(high - laid, laid - low)
        worst = max(((strain(kinds[w["kind"]], half, long, bends), w) for w in lines(text, n, fitted) if "screen" in kinds[w["kind"]] or not w.get("sheathed")),
                    key=lambda q: q[0])
        full, part = swings(worst[0]), swings(worst[0] / 2)
        say(full >= WANTED, "turning", f"{n}: {half:.0f}° each way over {long:.0f} mm; the {worst[1]['name']} "
            f"lasts about {full:,.0f} full swings, {part:,.0f} half ones")
        longer = math.sqrt(long ** 2 + (math.radians(half) * reach_of(n, fitted, folder)) ** 2) - long
        if longer > text["laid"]["slack"]:
            say(False, "turning", f"{n}: turning takes up {longer:.1f} mm; the slack is {text['laid']['slack']:g}")
        if text["laid"]["slack"] > SLACK:
            say(False, "turning", f"{n}: {text['laid']['slack']:g} mm of slack bunch up in the bore; {SLACK:g} at most")
    return out


def place_of(w, at, stretch, names, leaving):
    """Where a wire ends on the drawn arm, or None: a joint's socket, by its plug (the wires go on from the second one); one of our boards; an earth lug, on the metal between two joints."""
    if w.get("earth"):
        found = [s for n, s in names.items() if n.startswith("earth lug, ") and s["on"] == stretch]
    else:
        n = w.get("boards", {}).get(at) or f"{at} plug, {w.get('socket')}" + (" 2" if leaving else "")
        found = [names[n]] if n in names else []
    return np.array(found[0]["at"] if "at" in found[0] else np.mean(found[0]["ends"], axis=0), float) if found else None


def cuts(w):
    """A line's pieces: [(from, its first stretch, to, its last)]"""
    out, start, way, calls = [], None, w.get("through", []), w.get("calls", w.get("feeds", []))
    for n in way:
        start = start or (STARTS[n] if out else w.get("from", STARTS[n]), n)
        if n == "J4" and "J4" in calls:                                         # it calls at J4's back on its way
            out.append((*start, "J4", n))
            start = "J4", n
        if n == "J3" and "J4" not in calls or not w.get("whole") and (not calls or ENDS[n] in calls) or n == way[-1]:
            out.append((*start, ENDS[n], n))
            start = None
    return out


def passes(w, first, end, last):
    """The joints whose bores a piece goes through, in order."""
    way = w["through"]
    return [j for j in way[way.index(first):way.index(last) + 1] if j != "bench" and j != end]


def nearest(walk, p):
    """(where on a run its nearest point to p is, how far away)"""
    far = np.linalg.norm(np.array([q for _, q, _, _ in walk]) - p, axis=1)
    return walk[far.argmin()][0], far.min()


def beside_a_hold(text, every, names, folder=HERE):
    """Every wire that goes through a joint and not through the hold on each side of it, in words."""
    walk, wrong, used = track(every), [], set()
    grip = {n: [held(walk, names[h], reach_of(n, (), folder)) for h in pair] for n, pair in text["bore"].items()}

    def look(w, table, n, place, otherwise):
        """One end of a piece, beside joint n: does it meet the bundle on the outer side of the hold there?"""
        behind = table == "enters"
        hold, edge = text["bore"][n][not behind], min(grip[n][0]) if behind else max(grip[n][1])
        inside = lambda s: s - edge if behind else edge - s          # mm on the wrong side
        ways = [x for x, who in text[table].get(n, {}).items() if w["name"] in who]
        used.update((table, n, x, w["name"]) for x in ways)
        s = otherwise if place is None else nearest(walk, place)[0]
        if not ways and inside(s) > 0:
            wrong.append(f"{n}: {w['name']} {'starts' if behind else 'ends'} {inside(s):.0f} mm on the joint's side of the {hold}, and `{table}` names no way round it")
        for x in ways:
            if x not in names:
                wrong.append(f"{n}: {w['name']} goes by \"{x}\", which is not drawn")
                continue
            here, there = names[x]["points"][::-1 if behind else 1][::len(names[x]["points"]) - 1]
            s, off = nearest(walk, here)
            if off > reach_of(n, (), folder) + names[x].get("d", 0.0) / 2:          # a drawn wire may lie on the bundle
                wrong.append(f"{n}: \"{x}\" ends {off:.0f} mm beside the bundle")
            elif inside(s) > 0:
                wrong.append(f"{n}: \"{x}\" meets the bundle {inside(s):.0f} mm on the joint's side of the {hold}, which then does not grip {w['name']}")
            if place is not None and np.linalg.norm(there - place) > AWAY:
                wrong.append(f"{n}: \"{x}\" ends {np.linalg.norm(there - place):.0f} mm from where {w['name']} does")

    for w in lines(text):
        for name, first, end, last in cuts(w) if "count" in w and w["kind"] != "sleeve" else ():
            through = passes(w, first, end, last)
            if first != "bench":
                look(w, "enters", first, place_of(w, name, STRETCHES[STRETCHES.index(first) - 1], names, True), min(q[0] for q in walk if q[3] == first))
            if through:
                look(w, "leaves", through[-1], place_of(w, end, last, names, False), max(q[0] for q in walk if q[3] == last))
    return wrong + [f"{n}: \"{x}\" is named for {who} in `{table}`, which has no end there"
                    for table in ("enters", "leaves") for n, ways in text[table].items() for x, many in ways.items() for who in many if (table, n, x, who) not in used]


def pieces(w, text, items):
    """The wires to cut for one line: [(from, to, mm)]. Where the place of an end is drawn, the way from there is counted square, along the arm's three axes. A wire that goes on from a joint
    goes into that joint's hold by its way in `enters`; one that arrives leaves the bundle before the next hold."""
    import bought
    names, ways, way = {s["name"]: s for s in bought.shapes(("wired camera", "boards"))}, runs(items), w.get("through", [])
    if "taps" in w:
        return [(w.get("from", f"T at {j}"), j, length([names[f"wires, tap to {j}"]]) + 2 * text["tails"]) for j in w["feeds"]]
    every = [s for n in STRETCHES for s in ways.get(n, [])]
    if "between_holds" in w:
        return [(a, b, free_way(every, names[a], names[b], reach_of(n))[0] - SHORT) for n in way for a, b in [text["bore"][n]]]
    if "to_its_lug" in w:
        plugs, lugs = ({s["on"]: s for s in items if match(s["name"])} for match in (lambda n: re.fullmatch(r"J\d plug, CAN", n), lambda n: n.startswith("earth lug, ")))
        return [(s["name"][:2], lugs[on]["name"], float(np.abs(np.subtract(s["at"], lugs[on]["at"])).sum()) + text["tails"]) for on, s in plugs.items()]
    beyond = sum(length([names[n]]) if "points" in names[n] else max(names[n]["size"]) for n in w.get("along", []))
    if "over" in w:                                         # it ends before the clamp behind the base, from where on the wires are drawn
        return [(w["from"], w["to"], BENCH_TAIL)]
    if not way and "along" in w:                            # passes no joint: along its own drawn way on the base plate
        return [(w["from"], w["to"], w.get("before", BENCH_TAIL) + beyond + 2 * text["tails"])]
    walk = track(every)
    grip = {n: [held(walk, names[h], reach_of(n)) for h in pair] for n, pair in text["bore"].items()}
    begins, ends = ({n: f(s for s, _, _, m in walk if m == n) for n in STRETCHES if n in ways} for f in (min, max))

    def cut(name, first, end, last):
        a = place_of(w, name, STRETCHES[STRETCHES.index(first) - 1], names, True) if first != "bench" else None
        drawn = [names[x] for x, who in text["enters"].get(first, {}).items() if w["name"] in who and x in names]
        if drawn:
            s = nearest(walk, drawn[0]["points"][-1])[0]
            mm = max(length([d]) for d in drawn) + (0 if a is None else min(np.abs(a - d["points"][0]).sum() for d in drawn)) + text["spare"]
        elif a is None:
            s, mm = begins[first], text["tails"] + (w.get("before", BENCH_TAIL) if first == "bench" else 0)
        else:
            s = min(nearest(walk, a)[0], min(grip[first][0]))
            mm = np.abs(a - next(p for q, p, _, _ in walk if q == s)).sum() + text["spare"]
        b = place_of(w, end, last, names, False)
        if b is None:
            return name, end, mm + ends[last] - s + text["tails"]
        through = passes(w, first, end, last)
        out = [names[x] for x, who in text["leaves"].get(through[-1] if through else "", {}).items() if w["name"] in who and x in names]
        if out:
            return name, end, mm + nearest(walk, out[0]["points"][0])[0] - s + length(out[:1]) + np.abs(b - out[0]["points"][-1]).sum() + text["spare"]
        low = max(grip[through[-1]][1]) if through else s
        high = min(grip["J1" if last == "bench" else last if last == end else f"J{int(last[1]) + 1}"][0])
        return name, end, mm + min(q - s + np.abs(p - b).sum() for q, p, _, _ in walk if low <= q <= max(high, low + 1)) + text["spare"]

    out = [cut(*c) for c in cuts(w)]
    if "along" in w:
        out[-1] = (out[-1][0], w["to"], out[-1][2] + beyond)
    return out


def table(fitted=()):
    import bought
    text, items = load(), bought.shapes(fitted)
    print(f"{'line':<41}{'wire':<16}{'no.':>3}  {'fuse':<13}{'from':<34}{'to':<37}{'cut each':>8}")
    for w in lines(text, fitted=fitted):
        if w.get("on_board"):
            print(f"{w['name']:<41}{'on the board':<16}{'':>3}  {w['fuse']:<13}")
            continue
        for i, (a, b, mm) in enumerate(pieces(w, text, items)):
            head = (w["name"], w["kind"], w["count"], w.get("fuse", "-")) if i == 0 else ("", "", "", "")
            print(f"{head[0]:<41}{head[1]:<16}{head[2]:>3}  {head[3]:<13}{a:<34}{b:<37}{math.floor(mm) if 'between_holds' in w else math.ceil(mm / 10) * 10:>5.0f} mm" + (f"   twisted in pairs, {w['turns']} turns in 100 mm" if i == 0 and "turns" in w else ""))


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    if "list" in sys.argv[1:]:
        table(("wired camera",))
        return 0
    failed = 0
    for fitted in ((), ("tool plate", "wired camera"), ("cable with a screen",)):
        print(" + ".join(fitted) or "nothing fitted")
        found = check(fitted)
        failed += sum(not ok for ok, *_ in found)
        for ok, what, more in found:
            if not fitted or not ok or what in ("bores", "turning"):
                print(f"  {'pass' if ok else 'FAIL'}  {what:<22}{more}")
    print("Verdict:", "pass" if not failed else f"FAIL, {failed}")
    return int(bool(failed))


if __name__ == "__main__":
    sys.exit(main())
