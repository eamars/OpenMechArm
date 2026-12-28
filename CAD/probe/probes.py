"""The touch probes of probes.toml, and what follows from a row: the foot's sizes, the heights over the tool face, the shapes for the simulator.

Frame, in mm: the tool face is z = 0 and the probe reaches out along z; x points to the wrist camera, and the tool plate's wires leave towards -y.
"""
import math
import tomllib
from pathlib import Path

import dims as D

TABLE = Path(__file__).with_name("probes.toml")
BASE = (25.0, 14.0)         # half its length, and how thick it is under those heads: 6 of the screw are left for the plate
CORE = 18.25                # half the length of what stands higher: 0.5 beside the heads
HALF = 15.5                 # half its width: the tool plate's four M6 stay free beside it
CHAMFER = 2.0
PLAY = 0.3                  # a bore over its shank or neck
WALL = 8.0                  # what a nut pulls against
BEHIND = 8.0                # from the tool plate to where a cable leaves backwards: its two wires turn aside there
NUT_AIR = 0.6               # the slot over the nut's flats
SIDE_SCREW, OFF = 10.0, 0.5             # the two M3 x 10 on a shank, from -y; their heads stay so far off the metal
SIDE_FROM_END = 5.0
TIE = (10.0, 11.6)          # the hole for the cable's tie, at least so far out
PLUG = (9.0, 7.0, 30.0)     # the two wires' plug, latched: electronics' size, taken from the fan's in arm/bought.toml
PLUG_OFF = 1.5              # so far from the foot: over the heads of the side screws
PLUG_AT = 19.0              # its middle, over the tool face: in front of the holder's plate
METAL = 2.7e-6
_picked = None


def table():
    return {n: r for n, r in tomllib.loads(TABLE.read_text(encoding="utf-8")).items() if isinstance(r, dict)}


def pick(name):
    """From here on this is the probe on the arm. Before the simulator is imported: that reads the tip's place once."""
    global _picked
    _picked = name
    D.PROBE_HOLDER_FACE = 108.0 + table()[name]["lift"]


def fitted():
    return _picked or tomllib.loads(TABLE.read_text(encoding="utf-8"))["fitted"]


def follows(r):
    """A row's heights over the tool face and its foot."""
    kind, d, long = r["mount"]
    back, bore = D.TOOL_PLATE, d + PLAY
    out = dict(kind=kind, d=d, bore=bore, half=max(HALF, math.ceil(10 * (bore / 2 + 2.2)) / 10), slot=None, nuts=[])
    if kind == "shank":
        out |= dict(front=back + max(BASE[1] + 4.0, long))
        out |= dict(begins=out["front"] - long, end=out["front"] + r["body"][1])
    else:
        wide, thick = r["nut"]
        out |= dict(begins=back + BEHIND, slot=(wide + NUT_AIR) / 2)
        if kind == "neck":                              # its body lies on the foot's front
            out |= dict(front=out["begins"] + long, end=out["begins"] + long + r["body"][1])
            out["nuts"] = [out["front"] - WALL - thick]
        else:                                           # the lower nut stands a little further on than the body begins
            low = out["begins"] + 1.0
            out |= dict(front=low + thick + WALL, end=out["begins"] + long)
            out["nuts"] = [low, out["front"]]
        out["under"] = out["front"] - WALL              # the slot's end
    x = max(TIE[0], (max(0.0, (bore / 2 + 3.2) ** 2 - TIE[1] ** 2)) ** .5)
    return out | dict(tip=out["end"] + r["stylus"][0], tie=(-x, -TIE[1]))


def blocks(r):
    """The foot as boxes: its low and high corners."""
    f, back, y = follows(r), D.TOOL_PLATE, None
    y, top = f["half"], back + BASE[1]
    if f["slot"] is None:
        return {"base": ([-BASE[0], -y, back], [BASE[0], y, top]), "core": ([-CORE, -y, top], [CORE, y, f["front"]])}
    s, u = f["slot"], f["under"]
    out = {f"base {i}": ([min(w * s, w * BASE[0]), -y, back], [max(w * s, w * BASE[0]), y, top]) for i, w in ((1, -1), (2, 1))}
    out |= {f"leg {i}": ([min(w * s, w * CORE), -y, top], [max(w * s, w * CORE), y, f["front"]]) for i, w in ((1, -1), (2, 1)) if u > top}
    return out | {"wall": ([-CORE, -y, u], [CORE, y, f["front"]])}


def shapes(name=None):
    """The fitted probe as entries of arm/bought.toml, all on the tool face."""
    r = table()[name or fitted()]
    f, more = follows(r), dict(on="J6", fitted="touch probe", frame="tool face")
    volume = lambda a, b: (b[0] - a[0]) * (b[1] - a[1]) * (b[2] - a[2])
    for n, (a, b) in blocks(r).items():
        yield dict(name=f"touch probe, foot, {n}", box=[a, b], mass=volume(a, b) * METAL, **more)
    round_ = lambda n, z0, z1, d, kg=0.0: dict(name=f"touch probe, {n}", cylinder=[[0.0, 0.0, z0], [0.0, 0.0, z1], d], mass=kg, **more)
    for i, (x, y) in enumerate(screws(), 1):
        z = D.TOOL_PLATE + BASE[1]
        yield dict(name=f"touch probe, foot, screw {i}'s head", cylinder=[[x, y, z], [x, y, z + 3.0], 5.5], mass=0.0014, **more)
    for i, z in enumerate(f["nuts"], 1):
        yield round_(f"nut {i}", z, z + r["nut"][1], r["nut"][0] * 1.1547, 0.012)
    if f["kind"] == "shank":
        yield round_("shank", f["begins"], f["front"], f["d"])
        y, (a, b) = side_screws(r)
        yield dict(name="touch probe, foot, its two side screws' heads", box=[[-2.8, -y - 3.0, a - 2.8], [2.8, -y, b + 2.8]], mass=0.002, **more)
        yield round_("body", f["front"], f["end"], r["body"][0], r["kg"])
    elif f["kind"] == "neck":
        yield round_("neck", f["begins"], f["front"], f["d"])
        yield round_("body", f["front"], f["end"], r["body"][0], r["kg"])
    else:
        yield round_("body", f["begins"], f["end"], f["d"], r["kg"])
    reach, stem, ball = r["stylus"]
    yield round_("stylus", f["end"], f["tip"] - ball, stem, 0.001)
    yield round_("tip", f["tip"] - ball, f["tip"], ball, 0.0001)
    # The plug lies across the foot's -y side, level with the hole for the tie, all of it inside the circle of 64 that turns freely in a holder's mouth. The pad board's own two
    # wires come out of the plate's slot to its +x end. The probe's cable lies over the plug under the same tie, which so takes a pull at it, and turns back into the -x end
    y, half, x = -f["half"] - PLUG_OFF - PLUG[1] / 2, PLUG[2] / 2, f["tie"][0]
    z = f["under"] + WALL / 2 - 0.6 if f["slot"] else PLUG_AT
    yield dict(name="touch probe, plug", box=[[-half, y - PLUG[1] / 2, z - PLUG[0] / 2], [half, y + PLUG[1] / 2, z + PLUG[0] / 2]], mass=0.003, hangs="touch probe, wires", **more)
    yield dict(name="cable tie, touch probe's cable", box=[[x - 1.3, y - PLUG[1] / 2 - 5.6, z - 1.0], [x + 1.3, y - PLUG[1] / 2 - 4.6, z + 1.0]], mass=0.0002, **more)
    yield dict(name="touch probe, wires, from the pad board", wire=[[0.0, -31.0, 2.6], [1.0, -31.5, 9.4], [half - 2.0, -26.0, 11.5], [half + 5.0, y, 14.0], [half + 4.0, y, z], [half, y, z]], thick=1.8, per_metre=3.0, **more)
    if r["cable"] == "side":
        thick, out_, mid = 4.5, -r["body"][0] / 2 - 0.6, (f["front"] + f["end"]) / 2
        over = y - PLUG[1] / 2 - thick / 2
        way = [[0.0, out_, mid], [0.0, min(out_ - 4.0, over), mid - 6.0], [x, over, f["front"]], [x, over, z - 6.0], [-half - 5.0, y, z - 5.0], [-half - 5.0, y, z], [-half, y, z]]
    else:
        thick, low = 3.6, D.TOOL_PLATE + 2.5
        over = y - PLUG[1] / 2 - thick / 2
        way = [[0.0, 0.0, low], [0.0, y, low], [x, over, max(low + 2.0, z - 9.0)], [x, over, z + 5.0], [-half - 5.0, y, z + 5.0], [-half - 5.0, y, z], [-half, y, z]]
    yield dict(name="touch probe, wires", wire=way, thick=thick, per_metre=25.0 if thick > 4 else 10.0, **more)


def screws():
    """Where the four M3 x 20 stand that go from the front into the tool plate."""
    return [(i * D.TOOL_FRONT[0], j * D.TOOL_FRONT[1]) for i in (1, -1) for j in (1, -1)]


def bolts(name=None):
    """The foot's screws as they are put in: (what they hold, the thing they come with, length, [(under the head, the way in)]), on the tool face."""
    r = table()[name or fitted()]
    yield "the touch probe's foot onto its tool plate", "touch probe, foot", 20, [([x, y, D.TOOL_PLATE + BASE[1]], [0.0, 0.0, -1.0]) for x, y in screws()]
    if follows(r)["kind"] == "shank":
        y, heights = side_screws(r)
        yield "the touch probe's shank in its foot", "touch probe, body", 10, [([0.0, -y, z], [0.0, 1.0, 0.0]) for z in heights]


def side_screws(r):
    """The two screws on a shank: how far out under their heads, towards -y, and their heights."""
    f = follows(r)
    low, high = max(D.TOOL_PLATE, f["begins"]) + SIDE_FROM_END, f["front"] - SIDE_FROM_END
    return f["d"] / 2 - PLAY / 2 + SIDE_SCREW, (low, high)
