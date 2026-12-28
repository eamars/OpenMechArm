"""Real CAM of the milled parts: plans it, and checks the tool paths Fusion makes by cutting the block along them.

  python CAD/cam.py plan [part]     from CAD/clampings.toml and the part's STEP file: every step with its tool, for Fusion (out/making/<part>/job.json)
  (in Fusion)                       CAD/cam_fusion.py makes the tool paths and writes them out as numbers
  python CAD/cam.py fusion          after each call to Fusion: is it ours, still the program it was when we took it, and without a new crash report?
  python CAD/cam.py check [part]    cuts the block along those paths, on a grid of 0.25 mm. Prints what is wrong, and the minutes
  python CAD/cam.py show [part]     draws what each clamping cuts and how the part is held (out/making/<part>/<part>.png)

What the check looks for, move by move: the tool in the part, the tool or its holder in a jaw, the holder in the metal, an end mill driven straight
down into metal, more metal taken than planned. And at the end: metal left standing, faces that were only roughed, and how much metal each jaw touches.
A part whose paths are missing or out of date is named and counted, and the others are still checked.
Feeds and speeds are ours, for a small mill with a 10 000 rpm spindle (assumed). The shop chooses its own; docs/making.md says what the result is good for.
"""

from __future__ import annotations

import contextlib
import hashlib
import io
import json
import math
import os
import subprocess
import sys
import textwrap
import tomllib
from pathlib import Path
from types import SimpleNamespace

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")                     # else each program reserves 1.5 GB for threads it has no use for
import numpy as np  # noqa: E402
from scipy import ndimage
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial import cKDTree

import dims
import machining
import mill
import solids
from workers import side_by_side            # arm/workers.py: solids knows the way there

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out" / "making"
G = 0.25                            # mm, the grid a clamping is cut on
V = mill.G                          # mm, the grid the block is kept on between clampings
BELOW = 0.5                         # how far below the part's lower edge its outline is cut
BOARD = 4.0                         # how deep a drill or cutter may go into a board that lies under the part
CHANGE = 8.0                        # s, a tool change (assumed)
KC = {"6061": 0.8, "steel": 2.5}     # J to cut 1 mm3; the steel is 42CrMo4 at about 30 HRC (assumed)
VC = 100.0                          # m/min, drills
RAPID = 24.0                        # m/min (assumed)

# end mills, three flutes: how far they reach (JLC's table, docs/mechanics.md), flute, feed mm/min at mill.RPM (at most 8000 for Ø20), and when roughing
# the width and the depth of one pass
MILLS = {20: dict(reach=95, flute=45, rpm=8000, feed=2400, wide=4.0, deep=16.0), 10: dict(reach=45, flute=25, rpm=10000, feed=1800, wide=2.0, deep=15.0),
         6: dict(reach=25, flute=16, rpm=10000, feed=1200, wide=1.0, deep=9.0), 4: dict(reach=15, flute=11, rpm=10000, feed=800, wide=.6, deep=6.0),
         3: dict(reach=12, flute=8, rpm=10000, feed=600, wide=.4, deep=3.0)}
STEEL = dict(vc=90.0, tooth=.004, wide=.1)        # 42CrMo4 at about 30 HRC with coated end mills: m/min, feed per tooth and width of a roughing pass as shares of the diameter (assumed)
THREAD = {"M2": .4, "M2.5": .45, "M3": .5, "M4": .7, "M6": 1.0, "M8": 1.25}
TAP = mill.TAP | {1.6: "M2", 6.8: "M8"}
TAPERED = 3                         # so many first turns of a tap cut no full thread: right through, it runs on by them, so that the thread is full at the far face
MAGNET, SENSOR = dims.MARK_MAGNET, dims.MARK_SENSOR      # blind holes whose floor is flat to its edge: a magnet lies on the one, and the other leaves a thin web that the magnet is read through
FLAT = 0.25                         # mm, the radius of a bevel cutter's tip, as cam_fusion.py describes it to Fusion
CHUCK = {50: 60.0, 28: 100.0, 19: 100.0}    # how long a chuck is, by the diameter of its nut
RELIEF = {(3.4, 2.5): "drill 3.4", (4.2, 2.5): "drill 4.2", (9.0, 6.8): "flat drill 9", (4.5, 4.0): "drill 4.5"}      # a wider hole that only lets the screw pass before its thread begins: one drill makes it


def slug(name):
    return name.replace(",", "").replace(" ", "-")


def step_file(name):
    arm = tomllib.loads((solids.REPO / "arm" / "arm.toml").read_text(encoding="utf-8"))
    skin = tomllib.loads((HERE / "skin" / "pieces.toml").read_text(encoding="utf-8"))["piece"]
    return HERE / (next(p["step"] for p in arm["part"] + arm["tool_part"] + skin if p["name"] == name) + ".step")


def unit(side):
    k, s = mill.AXES[side]
    a = np.zeros(3)
    a[k] = s
    return a


# ---------------------------------------------------------------- tools

def holder(d):
    """A collet chuck (50: ER32, 28: ER16, 19: ER11): its nut of this diameter, and the spindle's flange behind it. The two small ones are the long kind, for reaching
    down beside a tall wall."""
    return [(3.0, d - 4.0, d), (CHUCK[d] - 3.0, d, d), (30.0, 63.0, 63.0)]


def milling(metal):
    """The end mills as they run in this metal."""
    if metal == "6061":
        return MILLS
    turn = {d: round(min(mill.RPM, STEEL["vc"] * 1000 / math.pi / d)) for d in MILLS}
    return {d: m | dict(rpm=turn[d], feed=round(3 * turn[d] * STEEL["tooth"] * d), wide=round(STEEL["wide"] * d, 2), deep=min(m["deep"], float(d))) for d, m in MILLS.items()}


def tool(name, metal="6061"):
    """Everything about a tool by its name, `mill 20`, `drill 2.5`, `tap M3`: sizes in mm, rpm, mm/min. `mill 3 out 14` stands further out than JLC's table."""
    kind, size = name.rsplit(" ", 1) if name.startswith("flat") else name.split(" ", 1)
    if kind == "mill":
        d, _, out = size.partition(" out ")
        d = int(d)
        return dict(name=name, kind="flat end mill", d=d, tip=0, flutes=3, holder=50 if d > 10 else 28 if d > 4 else 19, **{k: milling(metal)[d][k] for k in ("reach", "flute", "rpm", "feed")} | ({"reach": int(out)} if out else {}))
    d = {"tap": lambda: float(size.split()[0].strip("M"))}.get(kind, lambda: float(size))()
    rpm = min(mill.RPM, VC * 1000 / math.pi / d)
    if kind in ("drill", "flat drill"):
        return dict(name=name, kind="drill", d=d, tip=118 if kind == "drill" else 180, flutes=2, reach=5 + 11 * d, flute=4 + 9 * d, rpm=round(rpm), feed=round(rpm * min(.02 * d, .2)), holder=28)
    if kind == "spot":
        return dict(name=name, kind="spot drill", d=d, tip=90, flutes=2, reach=30, flute=12, rpm=8000, feed=400, holder=28)
    if kind == "bevel":
        return dict(name=name, kind="chamfer mill", d=d, tip=90, flutes=3, reach=30, flute=d / 2, rpm=10000, feed=1000, holder=28)
    if kind == "tap":
        return dict(name=name, kind="tap right hand", d=d, tip=0, flutes=3, reach=10 + 8 * d, flute=3 * d, rpm=1000, feed=round(1000 * THREAD[size], 1), pitch=THREAD[size], holder=28)
    if kind == "ream":
        return dict(name=name, kind="reamer", d=d, tip=0, flutes=4, reach=15 + 8 * d, flute=5 * d, rpm=1500, feed=300, holder=28)
    raise ValueError(name)


# ---------------------------------------------------------------- the plan

def holes_by_side(shape, sides, drills=None):
    """The holes each clamping gets: from the first side that looks into the whole width of the hole and leaves room beside it for a drill's chuck, or if none does, the first that looks in.
    `drills`: which of the clampings drill at all."""
    probe, out = solids.Probe(shape), [[] for _ in sides]
    every = [h for h in mill.holes(shape) if 2 * h["r"] <= mill.DRILLED]
    for h in every:
        h["inner"] = next((o for o in every if o is not h and o["r"] < h["r"] - .1 and np.linalg.norm(np.cross(o["at"] - h["at"], h["axis"])) < .05
                           and abs(np.dot(o["at"] - h["at"], h["axis"])) < (o["height"] + h["height"]) / 2 + .1), None)
        looks = []
        for i, s in enumerate(sides):
            a = unit(s)
            if abs(h["axis"] @ a) < .99 or (drills and not drills[i]):
                continue
            u = np.roll(a, 1)
            round_it = [.9 * h["r"] * (math.cos(t) * u + math.sin(t) * np.cross(a, u)) for t in np.radians(range(0, 360, 30))]
            if all(probe.free(h["at"] + a * .01 + q, a) for q in [0 * a, *round_it]):
                looks.append((i, a, round_it))
        if not looks:
            raise ValueError(f"no clamping reaches the hole Ø{2 * h['r']:.1f} at {h['at'].round(1)}")
        room = lambda a: machining.stick_out(probe, h, a, machining.HOLDER) <= machining.drill_reach(2 * h["r"])
        i, a, round_it = next((l for l in looks if room(l[1])), looks[0])
        below = h["at"] - a * (h["height"] / 2 + .1)
        ring = [below + q for q in round_it]
        h["through"] = not probe.metal(below) and not any(probe.metal(q) for q in ring)
        h["seat"] = not probe.metal(below) and not h["through"]         # a flat floor with a smaller hole or slot in it
        h["clamping"] = i
        out[i].append(h)
    return out


def hole_steps(holes):
    """The steps for one clamping's holes, tool by tool."""
    size = lambda h: round(2 * h["r"], 2)
    face = lambda hs: [dict(r=h["r"], at=[float(v) for v in h["at"]]) for h in hs]
    under = {id(h["inner"]) for h in holes if h["inner"]}
    steps = []

    def add(name, tool_name, hs, **expr):
        if hs:
            steps.append(dict(name=name, strategy=expr.pop("strategy", "drill"), tool=tool_name, faces=face(hs), expr=expr))
    blind = lambda h, d: size(h) == d and not h["seat"] and not h["through"]
    magnets, sensors = [h for h in holes if blind(h, MAGNET)], [h for h in holes if blind(h, SENSOR)]
    holes = [h for h in holes if not blind(h, MAGNET)]
    seats, plain = [h for h in holes if h["seat"]], [h for h in holes if not h["seat"] and not blind(h, SENSOR)]
    kind = lambda h: "tap" if size(h) in TAP else "ream" if size(h) in mill.PIN else "bore" if size(h) >= 10 else "plain"
    relief = lambda h: bool(h["seat"] and h["inner"]) and (size(h), size(h["inner"])) in RELIEF
    open_ = lambda h: h["inner"] and h["inner"]["clamping"] < h["clamping"]                # the hole in it is there from an earlier clamping: it leads the drill
    sunk = lambda h: h["seat"] and (h["height"] > .6 * size(h) or relief(h))      # deep enough to be drilled first
    before = lambda h: {"ream": size(h) - .2, "bore": size(h) - 1.0}.get(kind(h), size(h))      # the drill that goes first
    groups = lambda hs, key: [(k, [h for h in hs if key(h) == k]) for k in sorted({key(h) for h in hs})]
    for d, hs in groups([h for h in holes if id(h) not in under and not open_(h) and (sunk(h) or not h["seat"])], lambda h: min(size(h), 6.0)):
        add(f"centre Ø{d:g}", "spot 6", hs, bottomHeight_mode="'from hole top'", bottomHeight_offset=f"-{.45 * d:.2f}mm")
    for d, hs in groups([h for h in seats if sunk(h)], size):
        add(f"sink Ø{d:g}", RELIEF[size(hs[0]), size(hs[0]["inner"])] if relief(hs[0]) else f"drill {d:g}", hs, cycleType="'chip-breaking'")
    for (d, through), hs in groups(plain, lambda h: (round(before(h), 2), h["through"])):
        deep = max(h["height"] for h in hs) > 3 * d
        add(f"drill Ø{d:g}", f"drill {d:g}", hs, cycleType="'deep-drilling'" if deep else "'drilling'",
            **(dict(drillTipThroughBottom="true", bottomHeight_offset="-0.3mm") if through else {}))
    add(f"drill Ø{SENSOR:g}", f"drill {SENSOR:g}", sensors, cycleType="'deep-drilling'", bottomHeight_offset="0.2mm")      # its point stops short of the floor, which the flat drill then cuts
    add(f"floor Ø{SENSOR:g}", f"flat drill {SENSOR:g}", sensors, cycleType="'drilling'")
    add(f"floor Ø{MAGNET:g}", "mill 4", magnets, strategy="bore", plungeAngle="4deg", topHeight_mode="'from hole top'", topHeight_offset="1mm")
    for d, hs in groups([h for h in seats if not relief(h)], size):
        long = max(h["height"] for h in hs)
        m = max((k for k in MILLS if k <= d - 1.0 and MILLS[k]["reach"] >= long), default=0) or max(k for k in MILLS if k <= d - .4 and MILLS[k]["reach"] >= long)
        add(f"floor Ø{d:g}", f"mill {m}", hs, strategy="bore", plungeAngle="4deg", **(dict(topHeight_mode="'from hole bottom'", topHeight_offset="2.5mm") if max(h["height"] for h in hs) > .6 * d else dict(topHeight_mode="'from hole top'", topHeight_offset="1mm")))
    for d, hs in groups([h for h in plain if kind(h) == "bore"], size):
        m = max(k for k in MILLS if k <= .75 * d and MILLS[k]["reach"] >= max(h["height"] for h in hs))
        add(f"bore Ø{d:g}", f"mill {m}", hs, strategy="bore", plungeAngle="3deg", **(dict(bottomHeight_offset="-0.3mm") if hs[0]["through"] else {}))
    for d, hs in groups([h for h in plain if kind(h) == "ream"], size):
        add(f"ream Ø{d:g}", f"ream {d:g}", hs, cycleType="'reaming'", bottomHeight_offset="-0.3mm" if hs[0]["through"] else "0.5mm")
    for (d, through), hs in groups([h for h in plain if kind(h) == "tap"], lambda h: (size(h), h["through"])):
        add(f"tap {TAP[d]}", f"tap {TAP[d]}", hs, cycleType="'tapping'", bottomHeight_offset=f"-{TAPERED * THREAD[TAP[d]]:.2f}mm" if through else "1mm")
    return steps


def plan(name):
    """Writes job.json: everything Fusion has to know, in Fusion's own words for each step."""
    how, shape = tomllib.loads((HERE / "clampings.toml").read_text(encoding="utf-8"))[slug(name)], solids.step(step_file(name))
    metal = how.get("metal", "6061")
    drills = [any(cut == "holes" or "holes" in cut and isinstance(cut, dict) for cut in c["cut"]) for c in how["clamping"]]
    if metal != "6061" and any(drills):
        raise ValueError(f"{name}: no speeds for drills in {metal}")
    corners = mill.triangles(shape).reshape(-1, 3)
    drilled = holes_by_side(shape, [c["up"] for c in how["clamping"]], drills) if any(drills) else [[] for _ in drills]
    coned = [np.array(a) for c in how["clamping"] for cut in c["cut"] if isinstance(cut, dict) and "cone" in cut for a in cut["at"]]
    drilled = [[h for h in hs if not any(np.linalg.norm(h["at"] - a) < 2.0 for a in coned)] for hs in drilled]        # those have steps of their own
    out = dict(name=name, step=str(step_file(name)), print=hashlib.md5(step_file(name).read_bytes()).hexdigest(), block=how["block"], clampings=[]) | ({"metal": metal} if metal != "6061" else {})
    for number, (c, holes) in enumerate(zip(how["clamping"], drilled), 1):
        up = unit(c["up"])
        low, high = float((corners @ up).min()), float((corners @ up).max())
        steps = []
        over = max([s[4] for s in c.get("screw", [])] + [float((np.array(j) @ up).max() - (np.array(how["block"]) @ up).max()) for j in c.get("jaw", [])] + [0.0])      # so high stand screws' heads and straps
        for cut in c["cut"]:
            cut = dict([cut.split()]) if isinstance(cut, str) and " " in cut else {cut: 0} if isinstance(cut, str) else dict(cut)
            what = next(iter(cut))
            d, already = int(cut[what]), len(steps)
            level = float(np.array(cut["at"]) @ up) if "at" in cut and what not in ("cone", "bore") else None
            to = cut["to"] * float(up.sum()) if "to" in cut else None
            m = milling(metal).get(d)
            avoid = dict(useShaftAndHolder="true", holderClearance="1mm", shaftClearance="0mm")
            if what == "holes":
                steps += hole_steps(holes)
            elif what == "rough":
                steps.append(dict(name=f"rough Ø{d}", strategy="adaptive", tool=f"mill {d}", expr=dict(
                    tolerance="0.1mm", optimalLoad=f"{m['wide']}mm", maximumStepdown=f"{m['deep']}mm", stockToLeave="0.3mm", verticalStockToLeave="0.2mm", minimumRampDiameter=f"{.3 * d}mm", ignoreStockLessThan="0.6mm",
                    bottomHeight_mode="'from surface bottom'", bottomHeight_offset=f"{(to if to is not None else low - BELOW) - low:.3f}mm", **avoid)))
            elif what == "face":
                steps.append(dict(name=f"face Ø{d}", strategy="face", tool=f"mill {d}", expr=dict(
                    bottomHeight_mode="'from surface top'", bottomHeight_offset=f"{(to if to is not None else high) - high:.3f}mm", stepover=f"{.6 * d}mm",
                    doMultipleDepths="true", doFinishingStep="true", maximumStepdown="2mm", finishingStepdown="0.3mm")))
            elif what == "floors":
                steps.append(dict(name=f"floors Ø{d}", strategy="flat", tool=f"mill {d}", expr=dict(
                    tolerance="0.01mm", stepover=f"{.6 * d}mm", tool_feedCutting=f"{.7 * m['feed']}mmpm",
                    bottomHeight_mode="'from surface bottom'", bottomHeight_offset=f"{(to - .1 if to is not None else low) - low:.3f}mm", **avoid)))
            elif what == "walls":
                steps.append(dict(name=f"walls Ø{d}", strategy="contour3d", tool=f"mill {d}", expr=dict(
                    tolerance="0.01mm", maximumStepdown=f"{cut.get('step', min(m['deep'], .8 * m['flute']))}mm", flatAreaMachining="false",
                    boundaryContainment="'outside'", boundaryOffset="2mm", tool_feedCutting=f"{.7 * m['feed']}mmpm",
                    bottomHeight_mode="'from surface bottom'", bottomHeight_offset=f"{(to if to is not None else low - BELOW + .2) - low:.3f}mm", **avoid)))
            elif what == "slopes":
                steps.append(dict(name=f"slopes Ø{d}", strategy="contour3d", tool=f"mill {d}", expr=dict(
                    tolerance="0.01mm", maximumStepdown=f"{cut.get('step', .5)}mm", flatAreaMachining="false", boundaryContainment="'outside'", boundaryOffset="2mm",
                    slopeConfinement="true", slopeAngleFrom=f"{cut.get('flattest', 15)}deg", slopeAngleTo="80deg",
                    bottomHeight_mode="'from surface bottom'", bottomHeight_offset=f"{(to if to is not None else low) - low:.3f}mm", **avoid)))
            elif what == "slot":
                steps.append(dict(name=f"slot Ø{d}", strategy="pocket2d", tool=f"mill {d}", loops=[cut["at"]], expr=dict(
                    tolerance="0.005mm", doMultipleDepths="true", maximumStepdown="1mm", useStockToLeave="false", rampType="'profile'",
                    topHeight_mode="'from surface top'", topHeight_offset=f"{level - high:.3f}mm",
                    bottomHeight_mode="'from surface bottom'", bottomHeight_offset=f"{to - low:.3f}mm")))
            elif what == "bevel":
                # along the lower edge of a drawn bevel: a circle, a small opening, or a straight line of our own, given by its two ends and the side the tool is on
                edge = dict(rim=dict(at=cut["at"], d=cut["d"])) if "d" in cut else dict(loops=[cut["at"]]) if "at" in cut else dict(lines=[dict(ends=ends, air=unit(air).tolist()) for *ends, air in cut["lines"]])
                steps.append(dict(name=f"bevel Ø{cut['d']:g}" if "d" in cut else "bevel", strategy="chamfer2d", tool=f"bevel {d}", **edge,
                                  expr=dict(chamferWidth="0mm", chamferClearance="0mm") | (dict(chamferTipOffset=f"{cut['tip']}mm") if "tip" in cut else {})))
            elif what == "bore":                            # recesses wider than what "holes" drills, in one spiral each
                steps.append(dict(name=f"bore Ø{cut['d']:g}", strategy="bore", tool=f"mill {d}", faces=[dict(r=cut["d"] / 2, at=a) for a in cut["at"]],
                                  expr=dict(plungeAngle="4deg")))
            elif what == "cone":
                wide, small, faces = cut["d"], cut["small"], [dict(r=cut["d"] / 2, at=a) for a in cut["at"]]
                steps += [dict(name="centre cones", strategy="drill", tool="spot 6", faces=faces, expr=dict(bottomHeight_mode="'from hole top'", bottomHeight_offset=f"-{.45 * small:.2f}mm")),
                          dict(name=f"pilot Ø{small:g}", strategy="drill", tool=f"drill {small:g}", faces=faces,
                               expr=dict(cycleType="'drilling'", drillTipThroughBottom="true", bottomHeight_offset=f"-{(wide - small) / 2 + .3:.2f}mm")),
                          dict(name=f"bore Ø{wide:g}", strategy="bore", tool="mill 6", faces=faces, expr=dict(plungeAngle="3deg")),
                          dict(name=f"cone Ø{wide:g}", strategy="drill", tool=f"spot {d}", faces=faces, expr=dict(cycleType="'drilling'", bottomHeight_offset=f"-{wide / 2:.2f}mm"))]
            else:
                raise ValueError(f"{name}: no step called {what!r}")
            for step in steps[already:]:
                if over:                                                    # from one place to the next above them. Fusion's own 5 mm goes through them
                    step["expr"] |= dict(retractHeight_mode="'from stock top'", retractHeight_offset=f"{over + 3:g}mm", clearanceHeight_mode="'from stock top'", clearanceHeight_offset=f"{over + 5:g}mm")
                if "start" in cut and what == "holes" and step["tool"].startswith("spot"):          # the block still stands over these holes: they are centred on it
                    deep = float(step["expr"]["bottomHeight_offset"].removesuffix("mm"))
                    step["expr"] |= dict(bottomHeight_mode="'from surface top'", bottomHeight_offset=f"{cut['start'] * float(up.sum()) - high + deep:.3f}mm")
                if "start" in cut:
                    step["expr"] |= dict(topHeight_mode="'from surface top'", topHeight_offset=f"{cut['start'] * float(up.sum()) - high:.3f}mm")
                if "out" in cut:
                    step["tool"] += f" out {cut['out']}"
                if "inside" in cut:
                    step["inside"] = [dict(at=a[:3], d=a[3]) for a in cut["inside"]]
                    step["expr"] |= dict(boundaryMode="'selection'", boundaryContainment="'inside'", boundaryOffset="0mm")
        out["clampings"].append(dict(name=f"{name} {number}, from {c['up']}", up=c["up"], right=c["right"], side=c["from"], held=c["held"], jaw=c.get("jaw", []), rest=c.get("rest", []), board=c.get("board", []), stays=c.get("stays", False), steps=steps) | {k: c[k] for k in ("screw", "bored") if k in c})
    out["tools"] = {t: tool(t, metal) | dict(chuck=holder(tool(t)["holder"])) for c in out["clampings"] for t in [s["tool"] for s in c["steps"]]}
    out["leaves"] = how.get("leaves", [])
    cuts = {k: v for k, v in out.items() if k not in ("step", "leaves")} | dict(clampings=[{k: v for k, v in c.items() if k not in ("side", "held")} for c in out["clampings"]])
    out["mark"] = hashlib.md5(json.dumps(cuts, sort_keys=True).encode()).hexdigest()        # tool paths belong to it. Other words for the same cuts leave it as it is
    folder = OUT / slug(name)
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "job.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    for c in out["clampings"]:
        print(c["name"], "|", c["held"])
        for s in c["steps"]:
            print(f"    {s['name']:<16}{s['tool']:<12}{len(s['faces']) if 'faces' in s else ''}")
    return out


# ---------------------------------------------------------------- the check

def seen_from(tri, x0, y0, n):
    """The highest point of a mesh over every cell of a grid, looking down z; -1e9 where there is nothing."""
    top = np.full(n, -1e9)
    off = np.array([1.7e-4, 2.3e-4])                        # never exactly on an edge
    for t in tri:
        a, b, c = (t[:, :2] - [x0, y0] - off) / G - .5
        i0, j0 = np.maximum(np.ceil(np.minimum(np.minimum(a, b), c)).astype(int), 0)
        i1, j1 = np.minimum(np.floor(np.maximum(np.maximum(a, b), c)).astype(int), np.array(n) - 1)
        det = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if i1 < i0 or j1 < j0 or abs(det) < 1e-12:
            continue
        i, j = np.arange(i0, i1 + 1)[:, None], np.arange(j0, j1 + 1)[None, :]
        u = ((i - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (j - a[1])) / det
        v = ((b[0] - a[0]) * (j - a[1]) - (i - a[0]) * (b[1] - a[1])) / det
        z = t[0, 2] + u * (t[1, 2] - t[0, 2]) + v * (t[2, 2] - t[0, 2])
        part = top[i0:i1 + 1, j0:j1 + 1]
        np.maximum(part, np.where((u >= 0) & (v >= 0) & (u + v <= 1), z, -1e9), out=part)
    return top


def round_(r, g):
    k = int(math.ceil(r / g))
    y, x = np.mgrid[-k:k + 1, -k:k + 1]
    return np.hypot(x, y) * g <= r


def spread(high, r, g=1.0):
    """For every place, the highest point within r of it, on a coarser grid of g."""
    q = round(g / G)
    n = [math.ceil(k / q) * q for k in high.shape]
    wide = np.full(n, -1e9)
    wide[:high.shape[0], :high.shape[1]] = high
    return ndimage.grey_dilation(wide.reshape(n[0] // q, q, n[1] // q, q).max((1, 3)), footprint=round_(r, g), mode="constant", cval=-1e9)


def moves(file, least):
    """The path as points at most `least` apart: x, y, z, feed, and the length of each small move."""
    p = np.loadtxt(file, ndmin=2)
    d = np.linalg.norm(np.diff(p[:, :3], axis=0), axis=1)
    k = np.maximum(np.ceil(d / least).astype(int), 1)
    i = np.repeat(np.arange(len(k)), k)
    t = (np.arange(k.sum()) - np.repeat(np.cumsum(k) - k, k) + 1) / k[i]
    return p[i, :3] + t[:, None] * (p[i + 1, :3] - p[i, :3]), p[i + 1, 3], d[i] / k[i]


def cut_step(file, t, high, jaws, x0, y0, least, kept, swept=None, heads=()):
    """Moves one tool along its path through the block's top (`high`, changed in place). Returns what it met. It stops where the path is plainly
    wrong: more than 1 mm inside the part (`least`) over more than 200 mm2. `kept`: the jaws' outlines as each tool meets them, the same for a whole clamping.
    `swept`: how deep a tool has been over each cell, metal or not. `heads`: the screws that hold the part, x, y, top and radius: a tool may pass close by them,
    so they are not looked for on the grid."""
    r, slope = (t["d"] - t.get("pitch", 0)) / 2, 1 / math.tan(math.radians(t["tip"] / 2)) if t["tip"] else 0.0
    blunt = FLAT if t["kind"] == "chamfer mill" else 0.0
    p, feed, length = moves(file, .5 if r >= 3 else .25)
    found = dict(stopped=False, removed=0.0, jaw=0, holder=0, plunge=0, at={}, power=0.0, force=0.0, width=0.0, peak=0.0, thin=0.0, deep=float(high.max() - p[:, 2].min()))
    cell = lambda g: (np.clip(((p[:, 0] - x0) / g).astype(int), 0, None), np.clip(((p[:, 1] - y0) / g).astype(int), 0, None))
    i1, j1 = cell(1.0)

    def over(top, radius, z, kept=None):
        if top.max() <= z.min():                            # nothing stands that high
            return np.zeros(len(p), bool)
        m = kept.get(radius) if kept is not None else None
        if m is None:
            m = spread(top, radius)
            if kept is not None:
                kept[radius] = m
        inside = (i1 < m.shape[0]) & (j1 < m.shape[1]) & (p[:, 0] >= x0) & (p[:, 1] >= y0)
        return inside & (m[np.minimum(i1, m.shape[0] - 1), np.minimum(j1, m.shape[1] - 1)] > z)
    chuck, z = t["holder"] / 2, p[:, 2]
    hit = (over(jaws, r, z, kept) | over(jaws, chuck, z + t["reach"], kept) | over(jaws, 31.5, z + t["reach"] + CHUCK[t["holder"]], kept))
    for x, y, top, radius in heads:
        far = np.hypot(p[:, 0] - x, p[:, 1] - y) - radius
        hit |= (far < r) & (z < top) | (far < chuck) & (z + t["reach"] < top)
    found["jaw"] = int(hit.sum())
    if hit.any():
        found["at"]["jaw"] = p[np.argmax(hit)]
    near = over(high, chuck, z + t["reach"]) | over(high, 31.5, z + t["reach"] + CHUCK[t["holder"]])         # with the metal as it stood before this step: to look at closely
    mills = "mill" in t["kind"] and t["kind"] != "chamfer mill"
    taken, spots, n = np.zeros(len(p)), np.zeros(len(p)), high.shape
    X, Y = x0 + (np.arange(n[0]) + .5) * G, y0 + (np.arange(n[1]) + .5) * G
    lowest = high.max()
    for count, k in enumerate(np.flatnonzero(z < lowest)):
        x, y, low = p[k]
        if count % 4000 == 3999 and (least - high > 1.0).sum() * G * G > 200:
            found["stopped"] = True
            break
        a, b = max(0, int((x - r - x0) / G)), min(n[0], int((x + r - x0) / G) + 1)
        c, d = max(0, int((y - r - y0) / G)), min(n[1], int((y + r - y0) / G) + 1)
        if a >= b or c >= d:
            continue
        far = (X[a:b, None] - x) ** 2 + (Y[None, c:d] - y) ** 2
        here = high[a:b, c:d]
        tip = np.where(far <= r * r, low + slope * np.maximum(np.sqrt(far) - blunt, 0) if slope else low, 1e9)
        if swept is not None:
            np.minimum(swept[a:b, c:d], tip, out=swept[a:b, c:d])
        more = here - tip
        if (more > 0).any():
            taken[k], spots[k] = more[more > 0].sum() * G * G, (more > 0).sum() * G * G
            np.minimum(here, tip, out=here)
        if near[k]:
            for radius, up in ((chuck, t["reach"]), (31.5, t["reach"] + CHUCK[t["holder"]])):
                a, b = max(0, int((x - radius - x0) / G)), min(n[0], int((x + radius - x0) / G) + 1)
                c, d = max(0, int((y - radius - y0) / G)), min(n[1], int((y + radius - y0) / G) + 1)
                if a < b and c < d and (high[a:b, c:d][(X[a:b, None] - x) ** 2 + (Y[None, c:d] - y) ** 2 <= radius ** 2] > low + up).any():
                    found["holder"] += 1
                    found["at"].setdefault("holder", p[k])
                    break
    found["removed"] = float(taken.sum() / 1000)
    if mills and taken.any():
        flat = np.hypot(*np.diff(p[:, :2], axis=0, prepend=p[:1, :2]).T)
        down = np.diff(z, prepend=z[0]) < -.02
        down &= (flat < .02) & (taken > .5 * math.pi * r * r * .05)
        found["plunge"] = int(down.sum())
        if down.any():
            found["at"]["plunge"] = p[np.argmax(down)]
        run = 8                                                # over about 4 mm of the way, as a single small move is too coarse for the grid
        smooth = lambda v: np.convolve(v, np.ones(run), "same")
        section = smooth(taken) / np.maximum(smooth(length), .1)                    # mm2
        rate = section * np.maximum(feed, 1.0) / 60                                 # mm3/s
        found["power"] = float((rate * t.get("kc", KC["6061"])).max() / 1000)
        found["force"] = float((rate * t.get("kc", KC["6061"])).max() / (math.pi * t["d"] * t["rpm"] / 60000))
        thin = smooth(taken) <= t["d"] / 4 * smooth(spots)                          # a cut no higher than a quarter of the tool, as in a spiral down and its last turn
        found["peak"], found["thin"] = (float(section[m].max()) if m.any() else 0.0 for m in (~thin, thin))
        order = np.argsort(-np.where(thin, 0, section))
        found["width"] = float(np.where(thin, 0, section)[order][min(np.searchsorted(np.cumsum(length[order]), 10 * t["d"]), len(p) - 1)])      # what it takes for longer than ten times its own width
    return found


def tried():
    """The check itself, on moves whose answer is known: what is wrong with it, if anything."""
    t, wrong = tool("mill 6"), []
    free = np.full((400, 400), -1e9)                            # 100 x 100 mm, a block 60 x 60 x 40 in it, its top at 0
    for words, path, jaw, reach, want in (
            ("a slot 6 wide, 5 deep, 80 long through a block of 60", [(10, 50, -5), (90, 50, -5)], None, 25, dict(removed=1.8, jaw=False, holder=False, plunge=False)),
            ("the same slot past a jaw", [(10, 50, -5), (90, 50, -5)], (80, 0), 25, dict(jaw=True)),
            ("30 deep with a tool that reaches 25", [(10, 50, -30), (90, 50, -30)], None, 25, dict(holder=True)),
            ("straight down into the middle", [(50, 50, 5), (50, 50, -5)], None, 25, dict(plunge=True))):
        high, jaws = free.copy(), free.copy()
        high[80:320, 80:320] = 0.0
        if jaw:
            jaws[jaw[0] * 4:jaw[0] * 4 + 40, 160:240] = jaw[1]
        file = OUT / "tried.path"
        OUT.mkdir(parents=True, exist_ok=True)
        np.savetxt(file, [(*q, 1200) for q in path])
        f = cut_step(file, t | dict(reach=reach), high, jaws, 0.0, 0.0, free, {})
        file.unlink()
        for k, v in want.items():
            if (abs(f[k] - v) > .05) if k == "removed" else bool(f[k]) != v:
                wrong.append(f"{words}: {k} came out as {f[k]}")
    return wrong


def off_axis(c, points):
    """How far points lie from the middle that this clamping's jaws are bored round."""
    d = points - np.array(c["bored"][:3])
    return np.linalg.norm(d - (d @ unit(c["up"]))[..., None] * unit(c["up"]), axis=-1)


def pressed(block, lo, c, screw):
    """How much metal lies under a screw's head, mm2, and how much lies where the head is, mm3."""
    at, r, high = np.array(screw[:3]), screw[3] / 2, screw[4]
    k = np.argwhere(block)
    k = (k + .5) * V + lo - at
    up = k @ unit(c["up"])
    near = np.linalg.norm(k - up[:, None] * unit(c["up"]), axis=1) < r
    return float((near & (up < 0) & (up > -V)).sum() * V * V), float((near & (up > 0) & (up < high)).sum() * V ** 3)


def touching(block, lo, box, c=None):
    """How much metal lies against each side of a box, or less than a cell away from it: the most of them, mm2; and how much lies inside it, mm3.
    With `c`, the box is a jaw bored round: what lies against the bore counts."""
    lo, (low, high) = np.array(lo), np.array(box)
    i = np.clip(np.round((low - lo) / V).astype(int), 0, block.shape)
    j = np.clip(np.round((high - lo) / V).astype(int), 0, block.shape)
    if c is not None:
        cells = np.argwhere(block[i[0]:j[0], i[1]:j[1], i[2]:j[2]]) + i
        far = off_axis(c, (cells + .5) * V + lo) - c["bored"][3] / 2
        return float(((far > -1.5) & (far < 0)).sum() * V ** 3 / 1.5), float((far > V).sum() * V ** 3)
    inside = block[i[0]:j[0], i[1]:j[1], i[2]:j[2]].sum() * V ** 3
    best = 0.0
    for k in range(3):
        for near, far in ((round((low[k] - lo[k]) / V) - 1, -1), (round((high[k] - lo[k]) / V), 1)):
            a, b = max(min(near, near + far), 0), min(max(near, near + far) + 1, block.shape[k])
            if a < b:
                s = [slice(i[q], j[q]) for q in range(3)]
                s[k] = slice(a, b)
                best = max(best, block[tuple(s)].any(k).sum() * V * V)
    return float(best), float(inside)


def grip(block, lo, c, i):
    """How much metal jaw i holds, mm2: what it touches itself, or through a packer, which is another of the jaws that it lies flat against."""
    touch = lambda box: touching(block, lo, box, c if "bored" in c else None)[0]
    own, a = touch(c["jaw"][i]), np.sort(np.array(c["jaw"][i], float), axis=0)
    for j, box in enumerate(c["jaw"]):
        b = np.sort(np.array(box, float), axis=0)
        flat, *face = sorted(np.minimum(a[1], b[1]) - np.maximum(a[0], b[0]))
        if j != i and abs(flat) < .01 and min(face) > 0:
            own = max(own, min(face[0] * face[1], touch(box)))
    return own


def turn(block, up, right):
    """The block's cells with the machine's x, y, z as their axes, all rising."""
    x, z = unit(right), unit(up)
    axes = [x, np.cross(z, x), z]
    order = [int(np.argmax(np.abs(a))) for a in axes]
    view = np.transpose(block, order)
    return view[tuple(slice(None, None, 1 if a[k] > 0 else -1) for a, k in zip(axes, order))], np.array(axes)


def only_roughed(tri, job, folder):
    """Faces that no finishing tool has touched, as [(mm2, middle)], largest first. A roughing cut leaves 0.2 to 0.3 mm on every face, less than the grid can show."""
    cross = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    area = np.linalg.norm(cross, axis=1) / 2
    tri, cross, area = (v[area > 1e-6] for v in (tri, cross, area))
    many = np.maximum(np.ceil(area).astype(int), 1)                       # a point for each mm2
    i = np.repeat(np.arange(len(tri)), many)
    a, b = ((.5 + np.arange(len(i)) * k) % 1 for k in (.7548776662, .5698402910))      # spread evenly
    a, b = np.where(a + b > 1, 1 - a, a), np.where(a + b > 1, 1 - b, b)
    at = tri[i, 0] + a[:, None] * (tri[i, 1] - tri[i, 0]) + b[:, None] * (tri[i, 2] - tri[i, 0])
    normal, each = (cross / (2 * area[:, None]))[i], (area / many)[i]
    lean = np.abs(normal @ np.array([unit(c["up"]) for c in job["clampings"]]).T)
    off = np.where(((lean > .999) | (lean < .02)).all(1), .12, .6)[:, None] * normal          # a slanted face is cut in steps, so it is looked at from further off
    q = np.concatenate([at + off, at - off])                            # one of the two lies in the part, where no tool goes: the other has to be cut
    lo, hi = np.array(job["block"])
    left = ((q > lo) & (q < hi)).all(1)
    runs = []
    for number, c in enumerate(job["clampings"], 1):
        axes = np.array([unit(c["right"]), np.cross(unit(c["up"]), unit(c["right"])), unit(c["up"])])
        for k, step in enumerate(c["steps"], 1):
            file, t = folder / f"{number}-{k}.path", job["tools"][step["tool"]]
            if step["strategy"] != "adaptive" and file.exists():
                p = moves(file, .5 if t["d"] >= 6 else .25)[0]
                level = np.ceil(p[:, 2] / .05 - 1e-6) * .05
                runs.append((len(np.unique(level)), t, p, level, q @ axes.T))
    for _, t, p, level, mine in sorted(runs, key=lambda r: r[0]):
        r, slope = t["d"] / 2 + .005, 1 / math.tan(math.radians(t["tip"] / 2)) if 0 < t["tip"] < 180 else 0.0
        for z in np.unique(level):
            left &= ~np.roll(~left, len(at))                            # cut on one side is done
            todo = np.flatnonzero(left & (mine[:, 2] >= z - .001))
            if len(todo):
                far = cKDTree(p[level == z, :2]).query(mine[todo, :2], distance_upper_bound=r)[0]
                left[todo[far <= (np.minimum(r, (mine[todo, 2] - z) / slope + .02 + (FLAT if t["kind"] == "chamfer mill" else 0)) if slope else r)]] = False
    left = left[:len(at)] & left[len(at):]
    at, each = at[left], each[left]
    if len(at) < 2:
        return []
    group = fcluster(linkage(at[:9000], "single"), 4.0, "distance")
    return sorted(((float(each[:9000][group == g].sum()), at[:9000][group == g].mean(0).round(1).tolist()) for g in np.unique(group)), reverse=True)


def opened(high, under, least, z0, q):
    """The heights once more, where a cut has gone through into a hole that an earlier clamping made from the other side: there the next metal lies
    deeper. `under`: for each cell of the block, the top of the metal from that cell downwards. Never lower than the part itself (`least`)."""
    i, j = (np.arange(n) // q for n in high.shape)
    deep = np.ceil((high - z0) / V - 1e-6).astype(int) - 1                  # the cell just below the surface
    there = (deep >= 0) & (deep < under.shape[2])
    next_ = under[i[:, None], j[None, :], np.clip(deep, 0, under.shape[2] - 1)]
    return np.where(there, np.minimum(high, np.maximum(next_, least)), high)


class NotNow(Exception):
    """Why a part cannot be checked: `state` for the last line, and the reason in words."""
    def __init__(self, state, why):
        super().__init__(why)
        self.state = state


def current(name):
    """The plan and the times of its tool paths, if the paths belong to the plan and the plan to the part as it is drawn now."""
    folder = OUT / slug(name)
    if not (folder / "job.json").exists() or not (folder / "times.json").exists():
        raise NotNow("without tool paths", "no tool paths here. Only Fusion makes them, and they are not kept in git (docs/making.md)")
    job, times = (json.loads((folder / f).read_text(encoding="utf-8")) for f in ("job.json", "times.json"))
    if job["print"] != hashlib.md5(step_file(name).read_bytes()).hexdigest():
        raise NotNow("out of date", "its STEP file has changed since the plan was made")
    if times["job"] != job["mark"]:
        raise NotNow("out of date", "its plan has changed since the tool paths were made")
    return job, times


def check(name):
    folder = OUT / slug(name)
    job, times = current(name)
    shape = solids.step(step_file(name))
    tri = mill.triangles(shape)
    lo, hi = np.array(job["block"])
    block = np.ones(np.round((hi - lo) / V).astype(int), bool)
    bad, rows, stages, each, skins, total = [], [], [], [], [], 0.0
    for number, c in enumerate(job["clampings"], 1):
        cells, axes = turn(block, c["up"], c["right"])
        ends = np.sort(np.array([axes @ lo, axes @ hi]), axis=0)
        x0, y0, z0 = ends[0]
        top = np.where(cells.any(2), cells.shape[2] - np.argmax(cells[:, :, ::-1], 2), 0) * V + z0
        top[~cells.any(2)] = -1e9
        q = round(V / G)
        high = np.kron(top, np.ones((q, q)))
        n = high.shape
        part = seen_from(tri @ axes.T, x0, y0, n)
        least = ndimage.minimum_filter(part, 3, mode="nearest")             # the part's own height, a cell's width let go at every wall
        edge = 70                                                           # mm round the block in which jaws are looked for
        k = round(edge / G)
        jaws = np.full((n[0] + 2 * k, n[1] + 2 * k), -1e9)
        for kind in ("jaw", "rest", "board"):
            for i, box in enumerate(c[kind], 1):
                a, b = np.sort(np.array(box) @ axes.T, axis=0)
                s = [slice(max(0, round((a[m] - w + edge) / G)), max(0, round((b[m] - w + edge) / G))) for m, w in ((0, x0), (1, y0))]
                stands = b[2] - (BOARD if kind == "board" else 0.0)
                bored = c if kind == "jaw" and "bored" in c else None
                if bored:
                    X, Y = np.meshgrid(*[(np.arange(k_.start, k_.stop) + .5) * G + w - edge for k_, w in zip(s, (x0, y0))], indexing="ij")
                    middle = axes @ np.array(c["bored"][:3])
                    stands = np.where(np.hypot(X - middle[0], Y - middle[1]) > c["bored"][3] / 2, stands, -1e9)
                jaws[s[0], s[1]] = np.maximum(jaws[s[0], s[1]], stands)
                area, inside = touching(block, lo, box, bored)
                rows.append(f"      {kind} {i} touches {area:.0f} mm2 of metal")
                if inside > 20:
                    bad.append(f"{c['name']}: {kind} {i} lies {inside:.0f} mm3 deep in the metal")
                if kind == "jaw" and area < 60 <= (through := grip(block, lo, c, i - 1)):
                    rows[-1] = f"      jaw {i} holds {through:.0f} mm2 of metal through a packer"
                elif area < (60 if kind == "jaw" else 50):
                    bad.append(f"{c['name']}: {kind} {i} touches only {area:.0f} mm2")
        heads = []
        for i, screw in enumerate(c.get("screw", []), 1):
            middle = axes @ np.array(screw[:3])
            heads.append((middle[0], middle[1], middle[2] + screw[4], screw[3] / 2))
            area, inside = pressed(block, lo, c, screw)
            rows.append(f"      screw {i} presses on {area:.0f} mm2 of metal")
            if inside > 5 or area < 10:
                bad.append(f"{c['name']}: screw {i} presses on {area:.0f} mm2, and {inside:.0f} mm3 of metal is where its head should be")
        wide, floor = np.full(jaws.shape, -1e9), np.full(jaws.shape, -1e9)
        wide[k:-k, k:-k], floor[k:-k, k:-k] = high, least
        last, minutes, kept, began, swept = None, 0.0, {}, high.copy(), np.full(jaws.shape, 1e9)
        under = np.maximum.accumulate(np.where(cells, z0 + (np.arange(cells.shape[2]) + 1) * V, -1e9), axis=2)
        rows.insert(len(rows) - len(c["jaw"]) - len(c["rest"]) - len(c["board"]) - len(c.get("screw", [])), f"  {c['name']}: {c['held']}")
        for i, step in enumerate(c["steps"], 1):
            t, key = job["tools"][step["tool"]] | dict(kc=KC[job.get("metal", "6061")]), f"{number}-{i}"
            if key not in times["steps"] or not (folder / f"{key}.path").exists():
                bad.append(f"{c['name']}, {step['name']}: no tool path")
                continue
            before = np.maximum(least - wide[k:-k, k:-k], 0)
            f = cut_step(folder / f"{key}.path", t, wide, jaws, x0 - edge, y0 - edge, floor, kept, swept, heads)
            deep = least - wide[k:-k, k:-k]
            deep[deep <= before + .02] = 0
            wide[k:-k, k:-k] = opened(wide[k:-k, k:-k], under, least, z0, q)
            took = times["steps"][key]["seconds"] + (CHANGE if step["tool"] != last else 0)
            last, minutes = step["tool"], minutes + took / 60
            rows.append(f"      {step['name']:<14}{took / 60:5.1f} min  {f['removed']:6.1f} cm3" + (f"  at most {f['power']:.1f} kW, {f['force']:.0f} N" if f["power"] > .05 else ""))
            where = lambda m: [round(float(v), 1) for v in np.array([x0 + (np.argwhere(m).mean(0)[0] + .5) * G, y0 + (np.argwhere(m).mean(0)[1] + .5) * G, wide[k:-k, k:-k][m].min()]) @ axes]
            if (deep > .08).sum() * G * G > .5:
                bad.append(f"{c['name']}, {step['name']}: cuts {deep.max():.2f} mm into the part over {(deep > .08).sum() * G * G:.0f} mm2, about {where(deep > .08)}")
            if f["stopped"]:
                bad.append(f"{c['name']}, {step['name']}: the path is plainly wrong, not followed to its end")
            for what, words in (("jaw", "tool or holder in a jaw"), ("holder", "holder in the metal"), ("plunge", "end mill straight down into metal")):
                if f[what]:
                    bad.append(f"{c['name']}, {step['name']}: {words}, {f[what]} small moves, the first with the tip at {(f['at'][what] @ axes).round(1).tolist()}")
            m = milling(job.get("metal", "6061")).get(t["d"]) if t["kind"] == "flat end mill" else None
            if step["strategy"] == "adaptive":
                planned, thin = m["wide"] * min(m["deep"], f["deep"]), t["d"] * t["d"] / 4          # a thin cut may take the tool's whole width
                if f["width"] > 1.6 * planned or f["peak"] > 3 * planned:
                    bad.append(f"{c['name']}, {step['name']}: takes {f['peak']:.1f} mm2 at once, planned {planned:.1f}")
                if f["thin"] > thin:
                    bad.append(f"{c['name']}, {step['name']}: takes {f['thin']:.1f} mm2 at once in a thin cut, at most {thin:.1f}")
        for skin in skins:                                                 # what an earlier clamping left, and this one took off from the side
            at = skin["points"] @ axes.T
            i, j = np.clip(((at[:, 0] - x0) / G).astype(int), 0, n[0] - 1), np.clip(((at[:, 1] - y0) / G).astype(int), 0, n[1] - 1)
            skin["points"] = skin["points"][at[:, 2] < swept[k:-k, k:-k][i, j]]
        # a skin left on a flat face that was cut here: thinner than a cell of the block, so what is left standing at the end would not show it
        over = wide[k:-k, k:-k] - part
        flat = ndimage.maximum_filter(part, 5) - ndimage.minimum_filter(part, 5) < .01
        thin, count = ndimage.label(flat & (wide[k:-k, k:-k] < began - .02) & (over > .05) & (over < .7))
        for i, s in enumerate(ndimage.find_objects(thin), 1):
            here = thin[s] == i
            if here.sum() * G * G > 4:
                p = (np.argwhere(here) + [s[0].start, s[1].start] + .5) * G + [x0, y0]
                skins.append(dict(points=np.column_stack([p, part[s][here] + over[s][here] / 2]) @ axes, words=f"{c['name']}: a skin of {np.median(over[s][here]):.2f} mm left on a flat face"))
        after = wide[k:-k, k:-k].reshape(n[0] // q, q, n[1] // q, q).transpose(0, 2, 1, 3).reshape(n[0] // q, n[1] // q, q * q)
        after = np.median(after, 2)                                         # a cell goes when most of it was cut
        middle = z0 + (np.arange(cells.shape[2]) + .5) * V
        cells &= middle[None, None, :] <= after[:, :, None]
        for i in range(1, len(c["jaw"]) + 1):
            area = grip(block, lo, c, i - 1)
            if area < 60:
                bad.append(f"{c['name']}: after it jaw {i} touches only {area:.0f} mm2")
        for i, screw in enumerate(c.get("screw", []), 1):
            if pressed(block, lo, c, screw)[0] < 10:
                bad.append(f"{c['name']}: after it screw {i} has hardly any metal under its head")
        rows.insert(next(i for i, r in enumerate(rows) if r.startswith(f"  {c['name']}:")) + 1, f"      {minutes:.1f} min of cutting and tool changes")
        total += minutes
        each.append(minutes)
        stages.append(block.copy())
    for skin in skins:
        if len(skin["points"]) * G * G > 4:
            bad.append(f"{skin['words']}, {len(skin['points']) * G * G:.0f} mm2 about {skin['points'].mean(0).round(1).tolist()}")
    for area, at in only_roughed(tri, job, folder):
        if area >= 50:
            bad.append(f"only roughed, 0.2 mm or more still on it: {area:.0f} mm2 about {at}")
        elif area >= 10:
            rows.append(f"  note: only roughed, 0.2 mm or more still on it: {area:.0f} mm2 about {at}")
    grown = tuple(np.round((hi - lo) / V).astype(int))
    solid = mill.voxels(shape, lo, grown)
    whole, _ = ndimage.label(block, np.ones((3, 3, 3)))
    ours = np.bincount(whole[block & solid]).argmax() if (block & solid).any() else 0
    for what, cells in (("left standing", block & ~ndimage.binary_dilation(solid)), ("missing", ndimage.binary_erosion(solid, border_value=1) & ~block)):
        found, count = ndimage.label(cells, np.ones((3, 3, 3)))
        for i, s in enumerate(ndimage.find_objects(found), 1):
            size = (found[s] == i).sum() * V ** 3
            if size > 2.0:
                at = lo + (np.argwhere(found[s] == i).mean(0) + [k.start for k in s] + .5) * V
                a, b = lo + (np.array([k.start for k in s]) - 1) * V, lo + (np.array([k.stop for k in s]) + 1) * V
                if what == "left standing" and ours not in whole[s][found[s] == i] and any((a < q).all() and (b > p).all() for c in job["clampings"] for p, q in np.array(c["jaw"], float).reshape(-1, 2, 3)):
                    rows.append(f"  note: an offcut of {size:.0f} mm3, cut free of the part and held to the end, at {at.round(0).tolist()}")
                    continue
                known = next((k for k in job.get("leaves", []) if what == "left standing" and size <= k[3] and np.linalg.norm(at - k[:3]) < 3.0), None)
                if known:
                    rows.append(f"  note: {size:.0f} mm3 stay at {at.round(0).tolist()}: {known[4]}")
                    continue
                bad.append(f"{what}: {size:.0f} mm3 at {at.round(0).tolist()}")
    moved = sum(not c["stays"] for c in job["clampings"])                   # where only what holds the part changes, its place stays: not a clamping of its own
    print(f"{name}: {moved} clamping{'s' * (moved > 1)}{', held in two ways' * (moved < len(job['clampings']))}, {total:.1f} min of cutting and tool changes, block {(hi - lo).round(1).tolist()}")
    print("\n".join(rows))
    for b in bad:
        print("  FAIL ", b)
    print("  Verdict:", f"FAIL, {len(bad)} faults" if bad else "pass")
    np.savez_compressed(folder / "stages.npz", lo=lo, **{f"after{i}": s for i, s in enumerate(stages, 1)})
    (folder / "result.json").write_text(json.dumps(dict(minutes=total, each=each, bad=bad, rows=rows), indent=1), encoding="utf-8")
    return bad


# ---------------------------------------------------------------- the picture

def scene_tools():
    """What the pictures are drawn with (VTK): a mesh of triangles, a body from cells, an actor, and a finished scene as an image."""
    import vtk
    from vtk.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray, vtk_to_numpy

    def made(source):
        source.Update()
        return source.GetOutput()

    def actor(data, colour=None, solid=1.0):
        """`colour` None: the colours that the points of `data` carry."""
        m = vtk.vtkPolyDataMapper()
        m.SetInputData(data)
        a = vtk.vtkActor()
        a.SetMapper(m)
        m.SetScalarVisibility(colour is None)
        if colour:
            a.GetProperty().SetColor(*colour)
        a.GetProperty().SetOpacity(solid)
        a.GetProperty().SetAmbient(.42)                                             # so that a colour in the picture is the one its legend shows
        a.GetProperty().SetDiffuse(.68)
        return a

    def mesh(tri, finest=None):
        """Triangles as a body, each with corners of its own, so that it is shaded flat across an edge; cut into pieces of `finest` mm at most. Its edges come beside it, as lines."""
        points, cells = vtk.vtkPoints(), vtk.vtkCellArray()
        points.SetData(numpy_to_vtk(tri.reshape(-1, 3), deep=True))
        n = np.column_stack([np.full(len(tri), 3), np.arange(3 * len(tri)).reshape(-1, 3)]).astype(np.int64)
        cells.SetCells(len(tri), numpy_to_vtkIdTypeArray(n.ravel(), deep=True))
        data = vtk.vtkPolyData()
        data.SetPoints(points)
        data.SetPolys(cells)
        clean, normals, edges = vtk.vtkCleanPolyData(), vtk.vtkPolyDataNormals(), vtk.vtkFeatureEdges()
        clean.SetInputData(data)
        clean.SetTolerance(1e-6)
        edges.SetInputConnection(clean.GetOutputPort())
        edges.SetFeatureAngle(20)
        edges.BoundaryEdgesOff()
        edges.NonManifoldEdgesOff()
        edges.ColoringOff()
        last = clean
        if finest:
            last = vtk.vtkAdaptiveSubdivisionFilter()
            last.SetInputConnection(clean.GetOutputPort())
            last.SetMaximumEdgeLength(finest)
            last.SetMaximumTriangleArea(finest ** 2)
        normals.SetInputConnection(last.GetOutputPort())
        normals.ConsistencyOff()
        normals.SetFeatureAngle(20)
        return made(normals), made(edges)

    def lines(data, wide=1.6):
        a = actor(data, (.16, .18, .21))
        a.GetProperty().SetLineWidth(wide)
        a.GetProperty().LightingOff()
        a.GetMapper().SetResolveCoincidentTopologyToPolygonOffset()
        a.GetMapper().SetRelativeCoincidentTopologyLineOffsetParameters(-2, -2)
        return a

    def body(cells, lo, cell):
        """The skin of a block of cells, smoothed."""
        grid, padded = vtk.vtkImageData(), np.pad(cells, 1).astype(np.uint8)
        grid.SetDimensions(*padded.shape)
        grid.SetSpacing(cell, cell, cell)
        grid.SetOrigin(*(np.array(lo) - cell / 2))
        grid.GetPointData().SetScalars(numpy_to_vtk(padded.ravel(order="F"), deep=True))
        skin, smooth, normals = vtk.vtkFlyingEdges3D(), vtk.vtkWindowedSincPolyDataFilter(), vtk.vtkPolyDataNormals()
        skin.SetInputData(grid)
        skin.SetValue(0, .5)
        smooth.SetInputConnection(skin.GetOutputPort())
        smooth.SetNumberOfIterations(15)
        smooth.SetPassBand(.08)
        normals.SetInputConnection(smooth.GetOutputPort())
        normals.SetFeatureAngle(50)
        return made(normals)

    def paint(data, colour):
        """Each point's colour from colour(places, directions)."""
        at, out = vtk_to_numpy(data.GetPoints().GetData()), vtk_to_numpy(data.GetPointData().GetNormals())
        data.GetPointData().SetScalars(numpy_to_vtk(colour(at, out).astype(np.uint8), deep=True))
        return data

    def box(a, b):
        s = vtk.vtkCubeSource()
        s.SetBounds(a[0], b[0], a[1], b[1], a[2], b[2])
        return made(s)

    def rod(a, b, d, tip=None):
        """A cylinder from a to b; with `tip`, it ends in a cone so wide."""
        out = vtk.vtkAppendPolyData()
        a, b = np.array(a, float), np.array(b, float)
        if tip:
            cone, way = vtk.vtkConeSource(), (b - a) / np.linalg.norm(b - a)
            cone.SetHeight(1.2 * tip)
            cone.SetRadius(tip / 2)
            cone.SetDirection(*way)
            cone.SetCenter(*(b - way * .6 * tip))
            cone.SetResolution(40)
            out.AddInputData(made(cone))
            b = b - way * 1.1 * tip
        line, tube = vtk.vtkLineSource(), vtk.vtkTubeFilter()
        line.SetPoint1(*a)
        line.SetPoint2(*b)
        tube.SetInputConnection(line.GetOutputPort())
        tube.SetRadius(d / 2)
        tube.SetNumberOfSides(40)
        tube.CappingOn()
        out.AddInputData(made(tube))
        return made(out)

    def shot(actors, up, right, middle, lean=(.45, .80, .85), size=(1300, 1100), marks=(), wide=None):
        """The scene as whoever stands at the machine sees it, `right` to their right: the image, where the `marks` lie in it, and how many mm it is high."""
        scene = vtk.vtkRenderer()
        scene.SetBackground(1, 1, 1)
        for a in actors:
            scene.AddActor(a)
        front = np.cross(right, up)
        camera = scene.GetActiveCamera()
        camera.SetFocalPoint(*middle)
        camera.SetPosition(*(middle + 400 * (lean[0] * right + lean[1] * front + lean[2] * up)))
        camera.SetViewUp(*up)
        camera.ParallelProjectionOn()
        scene.ResetCamera()
        if wide:
            camera.SetParallelScale(wide / 2)
        window = vtk.vtkRenderWindow()
        window.SetOffScreenRendering(1)
        window.SetMultiSamples(8)
        window.SetSize(*size)
        window.AddRenderer(scene)
        window.Render()
        grab = vtk.vtkWindowToImageFilter()
        grab.SetInput(window)
        grab.ReadFrontBufferOff()
        image = vtk_to_numpy(made(grab).GetPointData().GetScalars()).reshape(size[1], size[0], -1)[::-1]
        places = []
        for q in marks:
            scene.SetWorldPoint(*q, 1.0)
            scene.WorldToDisplay()
            x, y, _ = scene.GetDisplayPoint()
            places.append((x, size[1] - y))
        return image, places, 2 * camera.GetParallelScale()
    return SimpleNamespace(actor=actor, mesh=mesh, lines=lines, body=body, paint=paint, box=box, rod=rod, shot=shot)


FRESH, THERE, STOCK = (242, 145, 60), (214, 217, 222), (150, 155, 163)          # cut in this clamping; the part's faces from before; metal that a later clamping takes away


def views(name):
    """A picture of each clamping, all to one scale: the part as it is drawn, what this clamping cuts in orange, what a later one still takes away in darker grey."""
    folder, _ = OUT / slug(name), current(name)
    if not (folder / "stages.npz").exists():
        raise NotNow("not checked yet", "nothing to draw before `python CAD/cam.py check` has cut it")
    job, kept, draw = json.loads((folder / "job.json").read_text(encoding="utf-8")), np.load(folder / "stages.npz"), scene_tools()
    lo, before, shape = kept["lo"], np.ones_like(kept["after1"]), solids.step(step_file(name))
    tri, solid, out = mill.triangles(shape), mill.voxels(shape, lo, kept["after1"].shape), []
    for number, c in enumerate(job["clampings"], 1):
        after = kept[f"after{number}"]

        def colour(old):
            def of(at, way):
                fresh = np.zeros(len(at), bool)
                for off in (.3, .8):                                                # a cut may be only one cell deep
                    i = np.floor((at + way * off - lo) / V).astype(int)
                    inside = ((i >= 0) & (i < before.shape)).all(1)
                    fresh[inside] |= before[tuple(i[inside].T)] & ~after[tuple(i[inside].T)]
                return np.where(fresh[:, None], FRESH, old)
            return of
        part, edges = draw.mesh(tri, 1.5)
        actors = [draw.actor(draw.paint(part, colour(THERE))), draw.lines(edges)]
        left = ndimage.binary_opening(after & ~solid, np.ones((3, 3, 3)))           # thinner than three cells it is only the grid
        if left.any():
            actors.append(draw.actor(draw.paint(draw.body(left, lo, V), colour(STOCK))))
        for kind, tone in (("jaw", (.30, .48, .78)), ("rest", (.45, .47, .50)), ("board", (.80, .68, .48))):
            actors += [draw.actor(draw.box(a, b), tone, .55) for a, b in c[kind]]
        up, right = unit(c["up"]), unit(c["right"])
        actors += [draw.actor(draw.rod(at, np.array(at) + up * high, d), (.30, .48, .78)) for *at, d, high in c.get("screw", [])]
        size = np.array(after.shape) * V
        middle = lo + size / 2
        big = max((job["tools"][s["tool"]] for s in c["steps"]), key=lambda t: t["d"])
        foot = middle + up * (abs(size @ up) / 2 + 12) + right * abs(size @ right) * .28
        for d, z0, z1, tone in ((big["d"], 0, big["reach"], (.85, .72, .25)), (big["holder"], big["reach"], big["reach"] + 25, (.35, .35, .38))):
            actors.append(draw.actor(draw.rod(foot + up * z0, foot + up * z1, d), tone))
        out.append(dict(actors=actors, up=up, right=right, middle=middle))
        before = after
    wide = max(draw.shot(**v)[2] for v in out)
    out = [draw.shot(**v, wide=wide)[0] for v in out]
    drawn = np.any([(v < 250).any(2) for v in out], 0)                      # the same frame for all, so that they stay to one scale
    (a, b), (c0, c1) = [np.flatnonzero(drawn.any(k))[[0, -1]] + [-10, 11] for k in (1, 0)]
    return job, [v[max(a, 0):b, max(c0, 0):c1] for v in out]


def show(name):
    """One picture a part: each clamping as the tool sees it from above."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    (job, pictures), folder = views(name), OUT / slug(name)
    minutes = json.loads((folder / "result.json").read_text(encoding="utf-8"))["each"]
    high = 6.2 * pictures[0].shape[0] / pictures[0].shape[1]
    figure, axes = plt.subplots(1, len(pictures), figsize=(6.4 * len(pictures), high + 2.3), squeeze=False)
    for k, (axis, view, c) in enumerate(zip(axes[0], pictures, job["clampings"])):
        axis.imshow(view)
        axis.axis("off")
        axis.set_title(textwrap.fill(f"{k + 1}. Tool over {c['side']}", 44) + "\n" + (f"{minutes[k]:.0f} min" if minutes[k] >= 1 else "under a minute"), fontsize=14)
        axis.text(.5, -.02, textwrap.fill("Held: " + c["held"], 62), transform=axis.transAxes, ha="center", va="top", fontsize=11)
    figure.suptitle(textwrap.fill(f"{name[0].upper() + name[1:]}: orange is what this clamping cuts, blue are the jaws, dark grey what it lies on"
                    + (", sand-coloured what a drill may enter" if any(c["board"] for c in job["clampings"]) else ""), 52 * len(job["clampings"])), fontsize=15)
    figure.subplots_adjust(left=.01, right=.99, top=1 - 1.3 / (high + 2.3), bottom=1 / (high + 2.3), wspace=.02)
    figure.savefig(folder / f"{slug(name)}.png", dpi=100)
    plt.close(figure)
    print(f"{name}: {(folder / (slug(name) + '.png')).relative_to(solids.REPO)}")


def fusion():
    """What is wrong with Fusion since it was taken (AGENTS.md): sentences. Its kernel for tool paths is a program of its own: that crash shows in the reports only."""
    claim = OUT.parent / "fusion-in-use.txt"
    if not claim.exists() or claim.read_text(encoding="utf-8").strip() != "making":
        return ["it is not taken for making: no call"]
    taken = claim.stat().st_mtime
    ask = "Get-Process Fusion360 -ErrorAction SilentlyContinue | ForEach-Object { '{0} {1}' -f $_.Id, ([DateTimeOffset]$_.StartTime).ToUnixTimeSeconds() }"
    running = [line.split() for line in subprocess.run(["powershell", "-NoProfile", "-Command", ask], capture_output=True, text=True, timeout=30).stdout.splitlines()]
    reports = sorted({f.name for f in (Path(os.environ["LOCALAPPDATA"]) / "Autodesk" / "CER").glob("*/*") if f.is_dir() and f.stat().st_ctime > taken})
    return ["it is not running"] * (not running) + [f"process {i} was started after it was taken" for i, began in running if int(began) > taken] + [f"crash report {name}" for name in reports]


def said(job):
    """One part's work in a process of its own; what it printed comes back in one piece."""
    what, name = job
    text = io.StringIO()
    with contextlib.redirect_stdout(text):
        try:
            state = "failed" if dict(plan=plan, check=check, show=show)[what](name) and what == "check" else "passed"
        except NotNow as e:
            state = e.state
            print(f"{name}: {e}\n  Verdict: {state}")
    return text.getvalue(), state


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if sys.argv[1] == "fusion":
        wrong = fusion()
        print("Fusion:", "; ".join(wrong) if wrong else "ours, the same program, no new crash report")
        return 1 if wrong else 0
    what, names = sys.argv[1], sys.argv[2:] or [p["name"] for p in tomllib.loads((HERE / "clampings.toml").read_text(encoding="utf-8")).values()]
    wrong, states = [], {}
    if what == "check":
        wrong = tried()
        print("Tried on four moves with a known answer:", "; ".join(wrong) if wrong else "right")
    with side_by_side(min(6, len(names))) as pool:
        for name, (text, state) in zip(names, pool.map(said, [(what, n) for n in names])):
            print(text, flush=True)
            states.setdefault(state, []).append(name)
    if what == "check":
        print("; ".join(f"{len(states.get(k, []))} {k}" + (f" ({', '.join(states[k])})" if k in states and k != "passed" else "")
                        for k in ("passed", "failed", "out of date", "without tool paths") if k in states or k != "without tool paths"))
        if not sys.argv[2:]:
            missing = mill.left_out("cut with real tool paths", names)
            print("".join(f"FAIL  {m}\n" for m in missing), end="")
            wrong += missing
    return 1 if wrong or set(states) - {"passed"} else 0


if __name__ == "__main__":
    raise SystemExit(main())
