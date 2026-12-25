"""Is the arm wired so that nothing overheats, sags, jams a bore or breaks? From the wire list in arm/wiring.toml and the
bundles' routes in arm/bought.toml.

Run:  python arm/wiring.py          the checks, one line each
      python arm/wiring.py list     every wire: thickness, from where to where, fuse, plugs, length to cut
      python arm/wiring.py plugs    every plug in every socket it fits, and what happens then

Looked at: that no line, fuse, end resistor or earth tie is missing and every joint is served; fuses against wires and plugs; heat;
voltage at the last joint; a short to the metal; braking against the supply; how full each bore is; how tightly each bundle
bends; what holds it; and what turning each joint through its full travel does to the finest copper strands. Hand sums: the
turning is good to a factor of ten at best, so the twist test on the bench decides (docs/electrics.md).

And every plug in every socket it fits: does something die there, and if not, how does it show? As if all of them lay side by side,
for on the bench they do. The pins of our own boards come from their KiCad files.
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
STARTS = dict(zip(STRETCHES, ("supply box", "J1", "J2", "J3", "forearm board", "J5", "J6")))
ENDS = dict(zip(STRETCHES, ("J1", "J2", "J3", "forearm board", "J5", "J6", "contact block")))
BACK = {"J1": "bench", "J2": "J1", "J3": "J2", "J4": "J4", "J5": "J4", "J6": "J5"}     # the stretch that comes to each joint's back

COPPER, SKIN = 8.96e-3, {"silicone": 1.2e-3, "teflon": 2.15e-3}     # g/mm³
PACKED = 1.15                       # a loose bundle's thickness over the square root of the sum of the wires' squares
FULL = .45                          # of a bore. 40 % is the rule for pulling wires through long pipes; ours are straight and 60 to 90 mm
CARRIES, HOLDS = .75, 1.35          # a blade fuse: share of its rating for good; what it may let through for half an hour (Littelfuse)
ROOM, CLAMPS, SKINS = 60.0, 95.0, 180.0     # °C: under a warm cover (EYOU's limit for its joints); printed clamps for good; the wires' skins
                                            # until a fuse blows (both take 200)
COOLS = 1e-5                        # W/mm²·K from a bundle to still air (assumed)
TWIST, SLACK = 25.0, 5.0             # mm a turn, at most, for a CAN pair (assumed); more slack than this bunches up in a bore
BENDS = 2.5                         # a wire bends no tighter than this many times its thickness
WANTED = 5000                       # full swings, stop to stop and back: 14 a day for a year. Our jobs turn no joint through more than
                                    # half its travel, which lasts five to ten times as long
SOFT_COPPER = (3.5 * 220 / 115000, 1.2 ** .6)      # Manson's rule for fatigue: strength over stiffness, and how far it draws out
LAY = 14.0                          # a conductor's strands go round once in this many thicknesses (assumed)
BENCH_TAIL = 1500.0                 # mm from the arm's base to the supply box
PLUGS = {"JST_GH_": "GH 1.25", "JST_SH_": "SH 1.0", "JST_ZH_": "ZH 1.5", "JST_XH_": "XH 2.5", "Molex_Mini-Fit_Jr_": "Mini-Fit 4.2", "Molex_Micro-Fit_": "Micro-Fit 3.0"}     # KiCad's name for each kind


def load(folder=HERE):
    return tomllib.loads((Path(folder) / "wiring.toml").read_text(encoding="utf-8"))


def lines(text, stretch=None, fitted=()):
    return [w for w in text["line"] if w.get("fitted") in (None, *fitted) and (stretch is None or stretch in w.get("through", []))]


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
    if hold["kind"] == "cylinder":
        a, b = hold["ends"]
        long = np.linalg.norm(b - a)
        s = (p - a) @ (b - a) / long
        q = np.array([abs(s - long / 2) - long / 2, np.linalg.norm(p - a - s * (b - a) / long) - hold["d"] / 2])
    else:
        q = np.abs(hold["axes"].T @ (p - hold["at"])) - hold["size"] / 2
    return float(np.linalg.norm(np.maximum(q, 0)))


def between(shapes, a, b, near):
    """The part of a run that lies free between two holds: (where it starts, where it ends), mm along the run."""
    s, last, touched = 0.0, shapes[0]["points"][0], {0: [], 1: []}
    for shape in shapes:
        s, last = s + np.linalg.norm(shape["points"][0] - last), shape["points"][-1]      # as corners() counts
        for p, q in zip(shape["points"], shape["points"][1:]):
            n = max(2, int(np.linalg.norm(q - p) / .5))
            for i in range(n):
                here = p + (q - p) * i / n
                for k, hold in enumerate((a, b)):
                    if beside(here, hold) < near:
                        touched[k].append(s + np.linalg.norm(here - p))
            s += np.linalg.norm(q - p)
    if not touched[0] or not touched[1]:
        return None
    first = max(touched[0])
    after = [t for t in touched[1] if t > first]
    return (first, min(after)) if after else None


def strain(kind, half, free, bends):
    """% stretch each way of the finest strands when the wire turns `half` degrees each way over `free` mm."""
    core = math.sqrt(kind["copper"] / .75 / math.pi)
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
            for ok, what in ((w["count"] == 2, "2 wires"), (w.get("twist"), "a twist"), (len(w.get("ends", [])) == 2, "a resistor at both ends"), (w.get("plugs"), "its plugs")):
                if not ok:
                    say(False, "missing", f"{name} has not {what}")
            first, last = w.get("from", STARTS[way[0]]), f"{w['calls'][-1]}'s" if w.get("calls") else ENDS[way[-1]]        # never in the tool: it may be off
            if len(w.get("ends", [])) == 2 and not (first in w["ends"][0] and last in w["ends"][1]):
                say(False, "missing", f"{name}: its two resistors belong at the {first} and at {last.replace("'s", '') if w.get('calls') else 'the ' + last}")
            if w.get("twist", 0) > TWIST:
                say(False, "missing", f"{name}: a turn in {w['twist']:g} mm is no twisted pair; {TWIST:g} at most")
        elif not (w.get("earth") or w.get("signal") or "each_joint" in w or "USB" in name):
            say(False, "missing", f"{name}: neither power with its return, nor CAN, nor earth")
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
    text, items, out = load(folder), bought.shapes(fitted, folder), []
    arm = tomllib.loads((Path(folder) / "arm.toml").read_text(encoding="utf-8"))
    catalogue = tomllib.loads((Path(folder) / "joints.toml").read_text(encoding="utf-8"))
    joints, kinds = {j["name"]: dict(j, spec=catalogue[j["model"]]) for j in arm["joint"]}, text["kind"]
    ways, names = runs(items), {s["name"]: s for s in items}
    say = lambda ok, what, more: out.append((bool(ok), what, more))

    whole(text, say)
    if not all(ok for ok, *_ in out):
        return out                                          # the rest would only repeat it
    for w in lines(text, fitted=fitted):
        if "fuse" in w:
            f = text["fuse"][w["fuse"]]["amps"]
            weakest = min((text["plug"][p] for p in w.get("plugs", [])), default=None)
            peak = max(w["peak"].values()) if isinstance(w["peak"], dict) else w["peak"]
            say(w["steady"] <= CARRIES * f and peak <= f and (weakest is None or weakest >= f), "fuses",
                f"{w['name']}: {w['steady']:g} A for good, {peak:g} at most, fuse {f:g}" + (f", plug {weakest:g}" if weakest else ""))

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

    for n, (a, b) in text["bore"].items():
        if n == "J1" and "slip ring" in fitted:
            continue                                        # the ring turns instead of the wires
        near = bundle(n, fitted, folder)[0] / 2 + 1.0
        found = [names.get(x) for x in (a, b)]
        if None in found:
            say(False, "turning", f"{n}: there is no {a if found[0] is None else b}")
            continue
        links = ("bench" if n == "J1" else f"J{int(n[1]) - 1}", n)
        if (found[0]["on"], found[1]["on"]) != links:
            say(False, "turning", f"{n}: its holds sit on {found[0]['on']} and {found[1]['on']}, not on {links[0]} and {links[1]}")
            continue
        free = between(every, *found, near)
        if free is None:
            say(False, "turning", f"{n}: the wires do not run from {a} to {b}")
            continue
        long, (low, high), laid = free[1] - free[0], joints[n]["limit"], text["laid"]["at"][n]
        half = max(high - laid, laid - low)
        bends = [(r, min(s - free[0], free[1] - s)) for r, _, s, _, _ in corners(every) if free[0] < s < free[1]]
        worst = max(((strain(kinds[w["kind"]], half, long, bends), w) for w in lines(text, n, fitted) if not w.get("sheathed")), key=lambda q: q[0])
        full, part = swings(worst[0]), swings(worst[0] / 2)
        say(full >= WANTED, "turning", f"{n}: {half:.0f}° each way over {long:.0f} mm; the {worst[1]['name']} "
            f"lasts about {full:,.0f} full swings, {part:,.0f} half ones")
        longer = math.sqrt(long ** 2 + (math.radians(half) * near) ** 2) - long
        if longer > text["laid"]["slack"]:
            say(False, "turning", f"{n}: turning takes up {longer:.1f} mm; the slack is {text['laid']['slack']:g}")
        if text["laid"]["slack"] > SLACK:
            say(False, "turning", f"{n}: {text['laid']['slack']:g} mm of slack bunch up in the bore; {SLACK:g} at most")
    return out


def pieces(w, text, items):
    """The wires to cut for one line: [(from, to, mm)]"""
    far, tail, way = {n: length(s) for n, s in runs(items).items()}, 2 * text["tails"], w.get("through", [])
    far["bench"] += BENCH_TAIL
    if "taps" in w:
        return [(f"T at {j}", j, length([s for s in items if s["name"] == f"wires, tap to {j}"]) + tail) for j in w["feeds"]]
    if "each_joint" in w:
        return [("each joint's CAN plug", "earth lug", w["each_joint"])]
    out, start, run = [], None, 0.0
    for n in way:
        start, run = start or (STARTS[n] if out else w.get("from", STARTS[n])), run + far[n] - (BENCH_TAIL - w["before"] if n == "bench" and "before" in w else 0)
        calls = w.get("calls", w.get("feeds", []))
        stops = n == "J3" or not w.get("whole") and (not calls or ENDS[n] in calls)
        if n == "J4" and ("J4" in calls or w.get("earth")):                     # passes J4's back on its way
            short = length([s for s in items if s.get("stretch") == "J4"][:1])
            out.append((start, "J4", short + tail))
            start, run = "J4", run - short
        if stops or n == way[-1]:
            out.append((start, ENDS[n], run + tail))
            start, run = None, 0.0
    return out


def on_boards(folder=HERE):
    """Every plug's socket on our own boards: {"t-board J1": (kind, [the net on each pin])}. Holes and terminals for single wires are left out."""
    out = {}
    for path in sorted((Path(folder).parent / "Hardware" / "boards").glob("*/*.kicad_pcb")):
        for name, body in re.findall(r'\n\t\(footprint "([^"]+)"(.*?)\n\t\)', path.read_text(encoding="utf-8"), re.S):
            label = re.search(r'"Reference" "([^"]+)"', body)[1]
            pins = dict(re.findall(r'\(pad "(\d+)" .*?\(net "([^"]*)"\)', body, re.S))
            kind = next((k for start, k in PLUGS.items() if name.split(":")[-1].startswith(start)), None)
            if kind or re.fullmatch(r"J\d+", label) and len(pins) > 1:
                out[f"{path.stem} {label}"] = (kind, [pins[str(i + 1)].lstrip("/") for i in range(len(pins))])
    return out


def swapped(folder=HERE):
    """[(what happens, plug, socket, sentence)] for every plug in every socket it fits. What happens: "dies", "excused", "noticed", "nothing", "not
    noticed"; or "missing", when wiring.toml does not say enough."""
    text, found, out = load(folder), on_boards(folder), []
    carries, fit = text["carries"], text["fit"]
    sort = {net: name for name, c in carries.items() for net in c.get("nets", [])}
    known = {s["name"]: [] for s in text["socket"]}               # {what it is for: [(kind, what each pin carries), ...]}
    for s in text["socket"]:
        for at in s.get("on", []):
            kind, nets = found.pop(at, (None, []))
            if not kind:
                out.append(("missing", s["name"], at, "there is no such socket on our boards, or of a kind that nobody has named"))
                continue
            pins = [sort.get(f"{at.split()[0]} {n}", sort.get(n, "" if n.startswith("unconnected-") else None)) for n in nets]
            out += [("missing", s["name"], at, f"nobody has said what {n} carries") for n, p in zip(nets, pins) if p is None]
            if (kind, pins) not in known[s["name"]] and None not in pins:
                known[s["name"]].append((kind, pins))
        if "plug" in s:
            known[s["name"]].append((s["plug"], s["pins"]))
    out += [("missing", at, at, "nobody has said what this plug is for") for at in found]

    volts = lambda pin, end: carries[pin][end] if pin else (0, 99)
    feeds = lambda pin, end: pin and carries[pin].get("supply") and carries[pin][end][0] > 0
    low = lambda pin: pin and carries[pin].get("low")
    excuse = {(e["plug"], e["socket"]): e["why"] for e in text.get("excused", [])}
    for a in text["socket"]:
        for b in text["socket"]:
            if a.get("unused") or "covered" in b:
                continue
            fits, harm = False, []
            for kind, plug in known[a["name"]]:
                for other, socket in known[b["name"]]:
                    spare = len(socket) - len(plug)
                    if not (kind == other and (spare == 0 or spare > 0 and kind in fit["narrower"]) or fit["into"].get(kind) == other):
                        continue
                    fits = True
                    for shift in range(spare + 1 if kind == other else 1):
                        for brings, has in zip(plug, socket[shift:]):
                            (gives, takes), (puts, stands) = volts(brings, "there"), volts(has, "here")
                            harm += [f"{gives:g} V of the {brings} on the {has}, which takes {stands:g}"] if gives > stands else []
                            harm += [f"{puts:g} V of the {has} on the plug's {brings}, which takes {takes:g}"] if puts > takes else []
                            harm += [f"{gives:g} V of the {brings} on the {has}"] if feeds(brings, "there") and low(has) else []
                            harm += [f"{puts:g} V of the {has} on the plug's {brings}"] if feeds(has, "here") and low(brings) else []
            pair = a["name"], b["name"]
            if a is b:
                what = a.get("alike") or ("nothing: there is only one" if len(a.get("on", [])) == 1 else "missing: nobody has said what happens when two of them are changed over")
                out.append((re.match("not noticed|[a-z]+", what)[0], *pair, what))
            elif fits and harm:
                why = excuse.pop(pair, None)
                out.append(("excused" if why else "dies", *pair, "; ".join(dict.fromkeys(harm)) + (f". But {why}" if why else "")))
            elif fits:
                out.append(("noticed" if "missed" in a else "missing", *pair, a.get("missed", "nobody has said how it shows")))
    return out + [("missing", *pair, "is excused, but does no harm or does not fit") for pair in excuse]


def table(fitted=()):
    import bought
    text, items = load(), bought.shapes(fitted)
    print(f"{'line':<30}{'wire':<16}{'no.':>3}  {'fuse':<13}{'from':<22}{'to':<15}{'cut each':>8}")
    for w in lines(text, fitted=fitted):
        if w.get("on_board"):
            print(f"{w['name']:<30}{'on the board':<16}{'':>3}  {w['fuse']:<13}")
            continue
        for i, (a, b, mm) in enumerate(pieces(w, text, items)):
            head = (w["name"], w["kind"], w["count"], w.get("fuse", "-")) if i == 0 else ("", "", "", "")
            print(f"{head[0]:<30}{head[1]:<16}{head[2]:>3}  {head[3]:<13}{a:<22}{b:<15}{math.ceil(mm / 10) * 10:>5.0f} mm")


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    if "list" in sys.argv[1:]:
        table(("wired camera",))
        return 0
    if "plugs" in sys.argv[1:]:
        for what, plug, socket, more in sorted(swapped()):
            print(f"{what:<13}{plug:<30}{'in: ' + socket:<34}{more}")
        return 0
    failed = 0
    for fitted in ((), ("tool plate", "wired camera"), ("slip ring",)):
        print(" + ".join(fitted) or "nothing fitted")
        found = check(fitted)
        failed += sum(not ok for ok, *_ in found)
        for ok, what, more in found:
            if not fitted or not ok or what in ("bores", "turning"):
                print(f"  {'pass' if ok else 'FAIL'}  {what:<22}{more}")
    print("every plug in every socket it fits")
    found = swapped()
    for want, sign in (("dies", "FAIL  "), ("missing", "FAIL  "), ("excused", "      "), ("not noticed", "      "), ("noticed", "      ")):
        for plug, socket, more in sorted(row[1:] for row in found if row[0] == want):
            print(f"  {sign}{want:<22}{plug}, in {socket}: {more}")
            failed += sign.strip() == "FAIL"
    if not any(row[0] in ("dies", "missing") for row in found):
        print(f"  pass  {'swapped plugs':<22}{len(found)} ways to put one in; nothing dies, but for what is excused")
    print("Verdict:", "pass" if not failed else f"FAIL, {failed}")
    return int(bool(failed))


if __name__ == "__main__":
    sys.exit(main())
