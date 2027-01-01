"""The assembly manual, made from the order of assembly (arm/order.toml): its pictures and its pages.

  python CAD/manual.py page       draws the pictures (CAD/manual_draw.py), puts the screws' and the cables' labels on them and writes docs/manual. The text: arm/order.toml, what to buy and
                                  print: BOM.csv, the cables: arm/cables.toml. Half an hour the first time; afterwards only what has changed is drawn again. `page shoulder` begins with
                                  the pictures of that page
  python CAD/manual.py ways       can each part be brought to its place past what is already there, and is every cable laid and plugged in? With numbers behind it, only the first, for these steps
  python CAD/manual.py lines 54   draws these steps' pictures and looks whether every border of a part that can be seen has its line; `page` does the same with each picture it draws, and stops at one that lacks one
  python CAD/manual.py current    is docs/manual that of the arm and the parts list as they are now, with every part in a page's list? Asked before a push and when a page is reported: in between, a manual
                                  that is a day old is no fault

A picture shows what is there at a step, what the step adds in blue and drawn apart along the way it comes in (`way` in arm/order.toml), and its screws. The check moves
each part along that same way, from 300 mm off to its place, past everything that is there by then, wires that are laid already too. The arm stands in its zero pose. What it
does not see: hands and whether somebody can hold the part, how wires and ties come in, as they bend, and a joint's sockets, as a joint is a few plain cylinders here.
"""

from __future__ import annotations

import hashlib
import inspect
import itertools
import json
import math
import os
import re
import shutil
import sys
import textwrap
import tomllib
from collections import Counter
from functools import lru_cache
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")                     # else each program reserves 1.5 GB for threads it has no use for
import numpy as np  # noqa: E402
from OCP.BRep import BRep_Tool
from OCP.TopAbs import TopAbs_FACE, TopAbs_VERTEX
from OCP.TopExp import TopExp_Explorer
from OCP.TopLoc import TopLoc_Location
from OCP.TopoDS import TopoDS

import fasteners
import fit
import harness
import order
import solids
from dims import BENCH_TOP
from screws import HEAD_HIGH, HOLDERS

sys.path[:0] = [str(solids.CAD / "bought"), str(solids.REPO / "arm"), str(solids.REPO / "tools"), str(solids.REPO / "Hardware" / "cables")]
import ends as wires_ends
import noted
import placing
import ready
import write_steps

OUT = solids.REPO / "out" / "making" / "manual"
DOCS = solids.REPO / "docs" / "manual"
FITTED = harness.FITTED
OTHER = [("boards", "touch probe", "wired camera"), ("boards", "hotend", "wired camera")]        # and with each of its other tools
SIZE = [1920, 1440]                     # as in the OpenTrickler manual
KEYS = {2.0: 1.5, 2.5: 2.0, 3.0: 2.5, 4.0: 3.0, 8.0: 6.0}   # mm, the hex key by the screw's thread
AWAY = 300.0                            # mm: from so far off a part is brought in
CLOSE = 2.6                             # a picture is at most so many times as wide as what the step adds ...
LEAST = 150.0                           # ... but shows this much, mm
NOT_BY_NAME = {"holder of the touch probe, post": "MET-PROBE-POST", "holder of .*, post": "MET-HOLDER-POST", "holder of .*, plate": "MET-HOLDER-PLATE", "holder of .*, foot": "MET-HOLDER-FOOT",
               "bench strip": "MET-BENCH-STRIP", "touch probe, foot$": "MET-PROBE-FOOT", "gripper, pinion": "PRT-GRIPPER-PINION", "tool plate": "MET-TOOL-PLATE"}      # drawn here under names BOM.csv does not know


# ---------------------------------------------------------------- what is there

def screw(thread, head):
    """A socket head cap screw from fasteners.rods()'s two cylinders, with its hexagon."""
    from OCP.BRepAlgoAPI import BRepAlgoAPI_Fuse
    from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace, BRepBuilderAPI_MakePolygon
    from OCP.BRepPrimAPI import BRepPrimAPI_MakePrism
    from OCP.gp import gp_Vec
    (a, b, d), (at, top, wide) = thread, head
    high = np.linalg.norm(top - at)
    out = (top - at) / high
    u = np.cross(out, [1, 0, 0] if abs(out[0]) < .9 else [0, 1, 0])
    u, r, corners = u / np.linalg.norm(u), KEYS[d] / math.sqrt(3), BRepBuilderAPI_MakePolygon()
    for t in np.radians(range(0, 360, 60)):
        corners.Add(solids.pnt(top - out * high * .5 + r * (math.cos(t) * u + math.sin(t) * np.cross(out, u))))
    corners.Close()
    hexagon = BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(corners.Wire()).Face(), gp_Vec(*(out * high))).Shape()
    return solids.pieces(solids.cut(BRepAlgoAPI_Fuse(solids.cylinder(a, b, d), solids.cylinder(at, top, wide)).Shape(), hexagon))[0]


@lru_cache
def screws():
    """Every group of screws: name -> dict(what it holds or sits on, size, length, the way it goes in, its rods)."""
    import room
    lengths = {key: (size, long) for size, long, _, _, _, _, key in fasteners.listed()}
    out = {}
    for g in fasteners.rods():
        a, b, d = g["rods"][0]
        size, long = lengths.get(g["name"], (f"M{d:g}", round(float(np.linalg.norm(b - a)))))
        out[g["name"]] = dict(g, size=size, long=long, into=(b - a) / np.linalg.norm(b - a))
    for name, (holds, group) in gripper()[1].items():
        rods = [r for at, into, long in group for r in ((at, at + long * into, 3.0), (at, at - 3.0 * into, 5.5))]
        out[name] = dict(name=name, part=holds, holds=holds, rods=rods, size="M3", long=group[0][2], into=group[0][1])
    for name, holds, long, group in probe_screws():
        rods = [r for at, into in group for r in ((at, at + long * into, 3.0), (at, at - 3.0 * into, 5.5))]
        out[name] = dict(name=name, part=holds, holds=holds, rods=rods, size="M3", long=long, into=group[0][1])
    for name, (holds, long, group) in hot_tool()[1].items():
        rods = [r for at, into in group for r in ((at, at + long * into, 3.0), (at, at - 3.0 * into, 5.5))]
        out[name] = dict(name=name, part=holds, holds=None, rods=rods, size="M3", long=long, into=group[0][1])
    for name, places in room.holder_screws().items():
        ways = {tuple(np.round(into)): [at for at, w in places if w @ into > .9] for _, into in places}
        for into, group in ways.items():                                    # those from above and those from below are drawn apart each on their own side
            into, long = np.array(into), HOLDERS[name][0]
            whole = name if len(ways) == 1 else f"{name}, {'from above' if into[2] < 0 else 'from below'}"
            out[whole] = dict(name=whole, part=None, holds=None, rods=[r for at in group for r in ((at, at + long * into, 8.0), (at, at - 8.0 * into, 13.0))], size="M8", long=long, into=into)
    return out


@lru_cache
def small_screws():
    """The screws that CAD/fasteners.py only counts, where they sit: those of the skin, its lights and fan, of our boards on printed parts, of the switch, the cameras and the probe's earth lug. The same as screws(), with `of`: what
    arm/order.toml calls them under [tight]."""
    sys.path.insert(0, str(solids.CAD / "trials"))
    import outside
    skin, listed, rows = outside.kf, {key: (size, long, what) for size, long, _, _, _, what, key in fasteners.listed()}, []
    its = lambda n: solids.pieces(solids.own_board(dict(board=every_thing()[n]))) if isinstance(every_thing()[n], tuple) else every_thing()[n]
    ends_ = lambda n: np.array([[getattr(q, c)() for c in "XYZ"] for b in [fit._box(write_steps.compound(its(n)))] for q in (b.CornerMin(), b.CornerMax())])
    pieces = {n: ([solids.Probe(s) for s in its(n)], *ends_(n)) for n in order.skin()}
    under = lambda n, ring: sum((q > pieces[n][1]).all() and (q < pieces[n][2]).all() and any(p.metal(q) for p in pieces[n][0]) for q in ring)
    for _, _, each in skin.SECTIONS.values():
        for at, into in each():                                             # of the piece its head lies on
            at, into = np.array(at, float), np.array(into, float) / np.linalg.norm(into)
            side = np.cross(into, np.eye(3)[np.argmin(np.abs(into))])
            ring = [at + .4 * into + 2.4 * (math.cos(a) * side / np.linalg.norm(side) + math.sin(a) * np.cross(into, side / np.linalg.norm(side))) for a in np.arange(8) * math.pi / 4]
            rows.append((max(pieces, key=lambda n: under(n, ring)), at, into))
    rows += [(name, np.array(at, float), np.array(into, float)) for name, at, into, _ in skin.seat_screws()]
    rows += [(b, at, into) for b in ("T board, base", "T board, shoulder", "T board, elbow", "clamp board") for at, into in harness.holes(b)]
    drilled = lambda part, r: [h for s in its(part) for h in solids.Probe(s).rounds() if abs(h["r"] - r) < .01]
    for thing, part, r, thick in (("lock switch", "switch bridge", .9, 0.0), ("camera, wired", "camera bracket", .9, 1.6), ("front camera", "front camera, post, foot", 1.15, 1.6), ("fixed camera", "fixed camera, head, foot", 1.15, 1.6)):
        for h in drilled(part, r):
            own = thing if thing != "camera, wired" or abs(h["axis"][0]) > .9 else "camera, wired, head"
            into = h["axis"] * np.sign(h["axis"] @ (h["at"] - ends_(own).mean(axis=0)))
            if own != thing or thing == "lock switch":                       # on the camera head's side it presses from outside; through the bridge it goes on into the switch's own holes
                into, thick = -into, 0.0
            far = h["at"] - (h["height"] / 2 + thick) * into if thick is not None else h["at"] + ((ends_(own) @ into).min() - h["at"] @ into) * into
            rows.append((thing, far, into))
    taken = [np.array(at) for *_, group in probe_screws() for at, _ in group]
    out = {}
    for h in drilled("tool plate", 1.25):                                   # the one thread that the foot leaves free; under its head the lug and two washers
        into = -tool_face()[:, 0] if abs(tool_face()[:, 0] @ h["axis"]) > .9 else -tool_face()[:, 2]
        if min(np.linalg.norm(np.cross(at - h["at"], h["axis"])) for at in taken) > 1.0:
            rows.append(("touch probe, foot", h["at"] - (h["height"] / 2 + 2.4) * into, into))
    for thing, at, into in rows:
        size, long, what = ("M3", 10, "the touch probe's earth lug onto its tool plate, with two wide washers") if thing == "touch probe, foot" else listed[thing]
        d, of = float(size[1:]), what if what in WHATS else thing
        g = next((g for g in out.values() if g["holds"] == thing and g["into"] @ into > .99), None)
        if g is None:
            n = 1 + sum(g["holds"] == thing for g in out.values())
            g = out.setdefault(f"{of}, {thing}, {n}", dict(name=thing, part=thing, holds=thing, size=size, long=long, into=into, of=of, rods=[]))
        g["rods"] += [(at, at + long * into, d), (at, at - d * into, {2.0: 3.8, 2.5: 4.5}.get(d, 5.5))]
    return out


@lru_cache
def every_screw():
    return screws() | small_screws()


def tightened(group):
    """How hard a group of screws is tightened, in words."""
    return order.tight(every_screw()[group].get("of", group))


def tool_face():
    """Where a tool is drawn: its own zero on the arm, as a matrix of 3 x 4."""
    from bought import all_frames
    at, turn = all_frames()["tool face"]
    return np.column_stack([turn, at])


def probe_screws():
    """The screws of the touch probe as its foot is drawn for them (CAD/probe): (group, the thing they come with, length, [(under the head, the way in)])."""
    put = lambda p, into: (tool_face() @ np.array([*p, 1.0]), tool_face()[:, :3] @ np.array(into, float))
    return [(name, holds, long, [put(*at) for at in group]) for name, holds, long, group in solids.bought_items.probes.bolts()]


@lru_cache
def gripper():
    """The gripper as it is drawn (CAD/gripper), closed: its things in place of the outlines arm/bought.toml has of them, and its screws: name -> (the thing they come with, [(under the head, the way in, length)])."""
    sys.path.insert(0, str(solids.CAD / "gripper"))
    import try_gripper                       # first: with it the drawing scripts run without Fusion
    import gripper_fusion as g
    from bought import all_frames, on_tool_face
    foot, on = np.eye(4), on_tool_face("gripper")
    foot[:3, 3], foot[:3, :3] = all_frames()["tool face"]
    place = (foot @ on)[:3]
    drawn = {n: solids.pieces(solids.placed(s, place)) for n, s in try_gripper.pieces(0.0).items()}
    out = {"motor": drawn["motor"], "body": drawn["body"], "pinion": drawn["pinion"]}
    for k in "+-":
        out |= {f"rail {k}": drawn[f"rail {k}"], f"finger {k}": drawn[f"jaw {k}"] + drawn[f"rubber {k}"], f"finger {k}, carriage": drawn[f"carriage {k}"], f"spring {k}": solids.pieces(solids.placed(try_gripper.moved(g.spring().shape(), 0.0, k == "-"), place)), f"spring {k}, rod": solids.pieces(solids.placed(try_gripper.moved(g.rod().shape(), 0.0, k == "-"), place))}
    put = lambda rows: [(place @ [*at, 1.0], place[:, :3] @ np.array(into, float), long) for at, into, long in rows]
    round_ = lambda rows: rows + [([-at[0], -at[1], at[2]], [-into[0], -into[1], into[2]], long) for at, into, long in rows]     # the other jaw's
    f, j = g.fixed_screws(), round_(g.jaw_screws())
    groups = {"the gripper's motor onto its tool plate": ("motor", f[:4]), "the gripper's pinion": ("body", g.pinion_screws()), "the gripper's body": ("body", f[4:8]), "the gripper's rails into its body": ("rail +", f[8:12]),
              "the gripper's stops for its jaws": ("body", f[12:14]), "the gripper's jaws onto their carriages": ("finger +", [r for r in j if r[2] == 10]),
              "the gripper's springs, in the body +": ("spring +, rod", f[14:15]), "the gripper's springs, in the body -": ("spring -, rod", f[15:16]), "the gripper's board onto its body": ("board", f[16:18]),
              "the gripper's supply board onto its body": ("supply board", f[18:])}
    return {f"gripper, {n}": x for n, x in out.items()}, {n: (f"gripper, {holds}", put(rows)) for n, (holds, rows) in groups.items()}


@lru_cache
def hot_tool():
    """The printhead and the cooling fan as they look (CAD/bought), in place of the boxes arm/bought.toml has of them, and the hot tool's screws by what arm/order.toml calls them in a step's `kit`:
    name -> (what their heads sit on, length, [(under the head, the way in)]). Not its earth lug's: that one goes in on the side its step's picture does not show."""
    sys.path.insert(0, str(solids.CAD / "trials"))
    import outside                          # first: with it the drawing scripts run without Fusion
    import blower
    from bought import all_frames
    c, frames = outside.cf, {n: np.column_stack([turn, at]) for n, (at, turn) in all_frames().items()}
    of = tomllib.loads((solids.CAD / "bought" / "models.toml").read_text(encoding="utf-8"))["hotend, printhead"]
    head = solids.pieces(solids.placed(solids.step(solids.REPO / of["file"]), frames[of["frame"]] @ np.vstack([of["place"], [0, 0, 0, 1]])))
    drawn = {"extruder": [s for s in head if np.ptp(boxed([s]).reshape(2, 3), axis=0).max() < 80.0],          # without the rod that stands for the filament
             "hotend, cooling fan": [s for _, piece in blower.in_place() for s in solids.pieces(solids.placed(piece, frames["nozzle"]))]}
    put = lambda frame, rows: [(frames[frame] @ np.array([*at, 1.0]), frames[frame][:, :3] @ np.array(into, float)) for at, into in rows]
    up, plate = (0, 0, 1), [[x, i * y, c.ORBITER_SHELF] for x, y in (c.WEDGE_HIGH, c.WEDGE_LOW) for i in (-1, 1)]         # the first is the one at the nozzle, on the board's side
    mast = c.MAST_BRACKET
    return drawn, {
        "the hot tool's wedge onto its tool plate": ("tool plate", 10, put("wedge", [([x, y, z - 2.8], up) for x, y, z in c.wedge_nuts()])),
        "the printhead onto its plate": ("hotend, plate", 10, put("Orbiter plate", [([x, y, c.ORBITER_HEADS], up) for x in c.ORBITER_HOLES[0] for y in c.ORBITER_HOLES[1]])),
        "the printhead's plate onto the wedge, the one that lies in it already": ("hotend, plate", 10, put("Orbiter plate", [(plate[0], (0, 0, -1))])),
        "the printhead's plate onto the wedge": ("hotend, plate", 10, put("Orbiter plate", [(at, (0, 0, -1)) for at in plate[1:]])),
        "the cooling fan and its duct onto their post": ("hotend, cooling fan", 30, put("Orbiter plate", [([c.WING["screw"], c.BLOWER_POST["y"][0] + 32.1, z], (0, -1, 0)) for z in c.BLOWER_POST["holes"]])),
        "the hot tool's board onto its post": ("hotend, power board", 20, put("Orbiter plate", [([c.WING["screw"], c.BOARD_POST["y"][0] - 24.6, z], (0, 1, 0)) for z in c.BOARD_POST["holes"]])),
        "the mast's bracket and its strap round the mast": ("filament path, spool holder", 20, put("mast bracket", [([i * mast["screws"][0], j * mast["screws"][1], mast["thick"]], (0, 0, -1)) for i in (-1, 1) for j in (-1, 1)]))}


def joint_model(j):
    """The maker's own model of a joint where it stands on the arm; the plain cylinders if his file is not here."""
    s, file = j["spec"], solids.REPO / "Hardware" / "vendor" / "models" / j["spec"].get("vendor_file", "none")
    if not file.is_file():
        return [p for group in solids.joint_shapes(j).values() for p in group]
    own, arm = np.column_stack(placing.frame(s["model_axis"])), np.column_stack(placing.stand(j))
    turn = arm @ own.T
    return solids.pieces(solids.placed(solids.step(file), np.column_stack([turn, j["face"] - turn @ np.array(s["model_output_face"])])))


@lru_cache
def plugs():
    """The places that arm/bought.toml keeps free for a plug: name -> the solids of the plug that sits there, as the cables' files have it, both halves of one between two wires. None where none is drawn.
    A picture shows the plug; the checks go by the place, which has room for either."""
    out = {s["name"]: [] for f in (*OTHER, FITTED) for s in solids.bought_items.shapes(f) if ready.kept_free(s["name"]) and not solids.bought_items.is_room(s["name"])}
    for p in wires_ends.plugs():
        if (n := re.sub(r", (sockets|pins)' half$", "", p["name"])) in out:
            out[n].append(wires_ends.solid(p)[0])
    return out


@lru_cache
def board_plugs():
    """Every plug that cables end in: name -> dict(solids, thing: what it sits in, cables: [(cable, which of its ends)], place: the name of the place arm/bought.toml keeps for it, or None where it keeps none, as in our boards, out: the way it is pulled)."""
    own = lambda p: re.sub(r", (sockets|pins)' half$", "", p["name"])
    return {p["name"]: dict(solids=[wires_ends.solid(p)[0]], thing=harness.owner(p["thing"]), cables=p["cables"], place=own(p) if own(p) in plugs() else None, out=p["pose"][:, 2]) for p in wires_ends.plugs() if p["cables"]}


@lru_cache
def late():
    """The ends of cables that have to pass a joint's bore first, and so get their plug or their housing only behind it: {(cable, which of its ends): the step in which they get it, counted from 0}. A step says so under `ends`; else it is
    the one that plugs them in."""
    laid, given = harness.history()[0], {n: k for k, s in enumerate(order.steps()) for n in s.get("ends", [])}
    first = lambda n: 0 if order.steps()[laid[n][0]].get("whole") else 1     # its front end goes in, and its rear end is finished before (the steps say so); what was made whole on the bench goes in backwards
    out = {(n, first(n)): given.get(n, math.inf if plugged[first(n)] is None else plugged[first(n)]) for n, (_, plugged) in laid.items() if passes(n)}
    if lost := [n for n in given if (n, 1) not in out]:
        raise SystemExit(f"arm/order.toml, ends: no cable that passes a joint: {', '.join(lost)}")
    return out


def fitted(name, side, number):
    """What is on a cable's end once this step is done: "plug", "contacts" without a housing, or "bare"."""
    (at, plugged), kind = harness.history()[0][name], ends()[name][side][0][0]
    if plugged[side] is not None and plugged[side] < number or (name, side) not in late() or late()[name, side] < number:
        shared = next((q for q in board_plugs().values() if (name, side) in q["cables"]), None)
        return "contacts" if kind in LATE and shared and not on_its_wires(shared, number) else "plug"
    return "contacts" if kind in LATE else "bare"


def on_its_wires(plug, number):
    """Whether a plug is on its wires once this step is done. One whose wires come in several steps gets its housing when it is plugged in."""
    laid = harness.history()[0]
    if any(n not in laid or laid[n][0] >= number for n, _ in plug["cables"]):
        return False
    if all(laid[n][1][side] is not None and laid[n][1][side] < number for n, side in plug["cables"]):
        return True
    return len({laid[n][0] for n, _ in plug["cables"]}) == 1 and all((n, side) not in late() or late()[n, side] < number for n, side in plug["cables"])


@lru_cache
def things():
    """All that can be drawn: every_thing() and the screws."""
    return every_thing() | {f"screws, {n}": [screw(g["rods"][i], g["rods"][i + 1]) for i in range(0, len(g["rods"]), 2)] for n, g in every_screw().items()}


def balls():
    """The tool plate's three balls, where they sit on the flange's pins: the model has them only as the lobes' weight."""
    import dims
    import mounts
    import tool_mount
    return {f"tool plate, ball {k}": [solids.BRepPrimAPI_MakeSphere(solids.pnt(mounts.on_flange(dims.MOUNT_AT, angle, tool_mount.BALL_UP)), dims.BALL / 2).Shape()] for k, angle in enumerate(dims.MOUNT_SEATS, 1)}


@lru_cache
def every_thing():
    """All that can be drawn but the screws: name -> its solids, or for one of our own boards and printed parts (which, where, how it lies). A printed part that arm/bought.toml knows as
    several boxes has the name of the one that shows it. Rooms that are only kept free are not there."""
    import room
    out = {n: [s] for n, s in solids.parts().items()} | {n: joint_model(j) for n, j in solids.joints().items()} | {n: solids.pieces(solids.step(f)) for n, f in order.skin().items()}
    for s, pieces in [*(s for tool in OTHER for s in solids.bought(tool)), *solids.bought(FITTED)]:
        if solids.bought_items.is_room(s["name"]) or "board" in s and not s.get("shown"):
            continue
        out[s["name"]] = tuple(s["board"]) if "board" in s else plugs().get(s["name"], pieces)
    out = {n: s for n, s in out.items() if len(s)}
    out = {n: s for n, s in out.items() if not n.startswith(("tool plate, lobe", "touch probe, foot, ", "gripper, body", "gripper, finger", "gripper, spring", "extruder, ", "hotend, heat", "nozzle"))} | gripper()[0] | hot_tool()[0] | {"tool plate": [solids.tool_parts()["tool plate"]], "touch probe, foot": [solids.placed(solids.tool_parts()["probe foot"], tool_face())]}
    out |= {n: [s] for n, s in room.holders() if "screw" not in n} | {n: [s] for n, s in room.strips()}
    (x, y), d = tomllib.loads((solids.REPO / "arm" / "bought.toml").read_text(encoding="utf-8"))["bench"]["hole"]                      # the arm's wires come up there: the piece of the top round it
    wide = solids.cut(solids.box([x - 35, y - 45, -BENCH_TOP], [-165, y + 45, 0]), solids.cylinder(np.array([x, y, -BENCH_TOP - 1.0]), np.array([x, y, 1.0]), d))
    return out | balls() | {"bench top": [solids.box([-165, -165, -BENCH_TOP], [165, 165, 0])], "wide hole through the bench top": [wide]}      # pieces of it


def laid_wire(n):
    """Whether a thing is one of the arm's wires, which a picture shows as they lie. A tool's own are not laid: they are parts of it, drawn as arm/bought.toml has them."""
    return solids.bought_items.is_wire(n) and not n.startswith(("gripper, ", "hotend, ", "touch probe, "))


@lru_cache
def records():
    """Every step: what is there before it (`old`), what it adds (`new`: name -> how far apart it is drawn), its screws, the cables it lays or plugs in, and its page and section."""
    known, units, out, section, page_, cabled = (*fit.names(), FOOT), {}, [], None, None, {}
    draw, seen = things(), False
    for number, step in enumerate(order.steps(), 1):
        name = step.get("apart", "arm")
        unit, way = units.setdefault(name, []), {k: sum(legs(v)) for k, v in step.get("way", {}).items()}
        new = {}
        cables, off = cabled.setdefault(name, []), {}
        fixed = [n for t in step.get("takes", []) for n in units[t] if n in order.skin()]       # a shell made ready on the bench gets its own screws only at the arm
        for t in step.get("takes", []):
            new |= dict.fromkeys(units.pop(t), way.get(t, np.zeros(3)))
            off |= dict.fromkeys(cabled.get(t, []), way.get(t, np.zeros(3)))        # what hangs on a unit comes along with it
            cables += cabled.pop(t, [])
        now = order._names(step, known)
        new |= {n: way.get(order.like(n, way), np.zeros(3)) for n in now if n in draw}
        fixed += [n for n in now if not ("apart" in step and n in order.skin())]
        held = [n for n, g in every_screw().items() if n.removesuffix(", from above").removesuffix(", from below") in (*step.get("screws", []), *(what for *_, what in step.get("kit", []))) or g["holds"] in fixed and g["holds"] is not None]
        for n in held:                                                      # outside whatever comes from the same side
            g, back = every_screw()[n], -every_screw()[n]["into"]
            if k := order.like(f"screws, {n}", way):
                new[f"screws, {n}"] = way[k]
                continue
            new[f"screws, {n}"] = back * (max([0.0, *(float(w @ back) for m, w in new.items() if not m.startswith("screws"))]) + g["long"] + HEAD_HIGH.get(g["rods"][1][2], 3.0) + 12.0)
        shows = {n: sum(legs(step["shows"][k])) for n in draw if (k := order.like(n, step.get("shows", {})))}
        page_, section = step.get("page", page_), step.get("section", None if "page" in step else section)
        drawn, bare = harness.lines(number), [n for n in dict.fromkeys(unit) if "only" in step and not order.like(n, step["only"]) or order.like(n, step.get("without", []))]
        put = dict(new)
        if drawn and "see" in step:                                         # its wires are drawn over the picture, in their colours; what a cable ends at stands in its place
            holds = tuple(harness.owner(e["thing"]) for x in drawn for e in x["ends"] if e["now"])
            put = {n: np.zeros(3) if n.startswith(holds) or order.like(n, step.get("still", [])) or re.fullmatch(r"J\d plug, (?!cap|empty).*", n) else w for n, w in new.items() if not laid_wire(n)}
            put |= {n: -screws()[n[8:]]["into"] * (screws()[n[8:]]["long"] + 4.0) for n in put if n.startswith("screws, earth lug")}     # close before its thread, which the lug hides
        old = [n for n in dict.fromkeys(unit) if n not in bare]
        put, old = ({n: w for n, w in put.items() if not laid_wire(n)}, [n for n in old if not laid_wire(n)])
        mine = {n for x in drawn for n in x["names"]}                       # its wires as they lie, in their colours, and those of earlier steps in outline, instead of the ways in arm/bought.toml
        before = [(None, thick, line + off.get(n, 0), n, on) for n in cables if n not in mine for thick, line, on, *_ in harness.shown([n], number)]
        ours = [(w[3], w[0], w[1], w[4], w[2]) for x in drawn for w in x["wires"]]
        hang, pulled = on_wires(number, {*old, *put} | set(shows), before + ours)
        wires = [(colour, thick, drawn_out(line, *(pulled.get((n, side), 0.0) for side in (0, 1)))) for colour, thick, line, n, _ in before + ours]
        wires += tips(number, ours)
        whose = lambda n: {c for c, _ in board_plugs()[n]["cables"]} if n in board_plugs() else {c for c in harness.harness() if n in grown_on(c, 0) + grown_on(c, 1)}
        fresh = {(n, side) for x in drawn for n in x["names"] for side in (0, 1) if x["laid"] or x["ends"][side]["now"]}       # the ends that the step is about
        about = lambda n: bool(set(board_plugs()[n]["cables"]) & fresh) if n in board_plugs() else bool(whose(n) & mine)
        old += [n for n in hang if not about(n)]
        put |= {n: w for n, w in hang.items() if n not in old or w.any()}
        cables += [n for x in drawn if x["laid"] and not x["held"] for n in x["names"]]
        blue = [n for n in (put | shows) if n != "bench top" and not (n in hang and n in old) and (n not in shows or shows[n].any()) and (unit or n in shows or order.like(n, way) or n.startswith("screws"))]           # what a unit begins with comes to nothing
        ghost = [t for t in dict.fromkeys(harness.owner(e["thing"]) for x in drawn for e in x["ends"] if e["points"] and not e["state"].startswith("through")) if t in things() and t not in old and t not in put and t not in shows]
        p = dict(number=number, step=step, page=page_, section=section, lines=drawn, links=harness.linked()[number - 1], wires=wires, old=old, new=put | shows, blue=blue, ghost=ghost,
                 screws=held, adds=now, fixed=fixed, label=step.get("label", {}), name=f"{number:02d}-" + "-".join("".join(c if c.isalnum() else " " for c in step["do"].lower()).split()[:5]))
        parts = [n for n in new if not laid_wire(n) and not n.startswith(WIRED) and (n not in plugs() or n[:2] in new)]       # a joint's empty plugs come along with it
        p["shots"] = [{}]
        if "see" in step and any(x["strands"] for x in drawn) and any(new[n].any() for n in parts):       # one job a picture: first what goes on, past the wires that are there, then the wires
            first = {n for x in drawn if x["laid"] and not x["held"] for n in x["names"]}
            then, off_ = on_wires(number - 1, {*old, *shows, *parts}, [w for w in before + ours if w[3] not in first])
            stay = [n for n in old if n not in hang]
            one = dict(lines=[], new={n: new[n] for n in parts} | shows | {n: w for n, w in then.items() if w.any()}, old=stay + list(then), blue=[n for n in blue if n in parts or n in shows], ghost=[], screws=[n for n in held if f"screws, {n}" in parts],
                       wires=[(None, thick, drawn_out(line, *(off_.get((n, side), 0.0) for side in (0, 1)))) for _, thick, line, n, _ in before + ours if n not in first], label={n: t for n, t in p["label"].items() if not n.startswith(WIRED)})
            two = dict(name=p["name"] + "-wires", wires=[(w[0], w[1], w[2] - off.get(o[3], 0)) for w, o in zip(wires, before)] + wires[len(before):], new={n: np.zeros(3) if n in parts else w for n, w in p["new"].items()}, blue=[n for n in blue if n not in parts], screws=[n for n in held if f"screws, {n}" not in parts],
                       label={n: t for n, t in p["label"].items() if n not in one["label"]}, close=True)
            p["shots"] = [one, two]
        out.append(p)
        seen = seen or "see" in step
        if seen:                                                            # what hangs under the bench before the first picture is not drawn
            unit += [n for n in new if n not in unit and n in draw] + [n for n in shows if n not in unit and n.startswith(("holder", "bench", "tool plate, ball"))]
    return out


@lru_cache
def pictures():
    """Every picture: a step has one, or two if it fits a part and lays or plugs in wires too."""
    return [in_sight(p | shot) for p in records() if "see" in p["step"] for shot in p["shots"]]


WIRED = "cable tie", "earth lug", "screws, earth lug", "temperature sensor", "mark's sensor"       # what belongs to the wires, where a step has a picture of these by themselves
REACHES = 15.0                          # mm: so near what it ends at a wire's end lies
METAL = 190, 190, 195                   # a contact, or bare strands
SEEN = .25                              # so much of a plug that has a label can be seen, or what hides it becomes a pale outline
EASES = 110.0                           # mm of its wires that go along with it
CLEARS = 12.0                           # mm: so far beyond its socket a plug is drawn that waits beside it


@lru_cache
def gap(name):
    """How many mm lie between a plug that is plugged in and its board, or its other half: less than none, so far does it reach in."""
    q, own, side = board_plugs()[name], points_of(name), name.rpartition(", ")[0]
    halves = [points_of(q["thing"])] if q["thing"] in things() else [points_of(n) for n in board_plugs() if n != name and n.rpartition(", ")[0] == side]
    if not halves:
        return math.inf
    other = np.concatenate(halves)
    flat = np.eye(3) - np.outer(q["out"], q["out"])
    a, b = own @ flat, other @ flat
    beside = ((b > a.min(0) - 1.0) & (b < a.max(0) + 1.0)).all(axis=1)
    return float((own @ q["out"]).min() - (other[beside] @ q["out"]).max()) if beside.any() else 0.0


def plugged_in(name, number):
    """Whether all wires of a plug are plugged in once this step is done."""
    laid = harness.history()[0]
    return all(n in laid and laid[n][1][side] is not None and laid[n][1][side] < number for n, side in board_plugs()[name]["cables"])


def on_wires(number, here, wires):
    """The plugs that are on the wires of a picture and that no place of arm/bought.toml shows: name -> how far beside its socket each is drawn, and so the end of each wire in it: {(cable, which of its ends): the same}.
    `here`: what else stands in the picture; `wires`: (colour, thickness, points, cable, the joints through which it goes on)."""
    out, short = {}, {}
    ends_ = {(n, side) for *_, n, on in wires for side in (0, 1) if not on[side]}
    for name, q in board_plugs().items():
        if q["place"] in here or not on_its_wires(q, number) or not ends_ & set(q["cables"]):
            continue
        waits = not plugged_in(name, number)
        waits = waits and (q["thing"] in here or name.endswith("sockets' half") and any(n != name and o["place"] == q["place"] and on_its_wires(o, number) for n, o in board_plugs().items() if q["place"]))       # its socket is there, or its other half
        out[name] = q["out"] * max(0.0, CLEARS - gap(name)) * waits
        short |= {e: out[name] for e in q["cables"] if waits}
    out |= {t: np.zeros(3) for n, side in ends_ for t in grown_on(n, side) if t in things() and t not in here and fitted(n, side, number) == "plug"}
    return out, short


@lru_cache(maxsize=None)
def grown_on(name, side):
    """The things that are on a cable's end from the start and come along with it, wherever their screw or their glue is: its lug, its temperature sensors."""
    end = harness.harness()[name]["ends"][side]
    if end.startswith("sensor"):
        at = harness.data("cables")["thing"].get(end, {}).get("at", {})
        return tuple(at.values()) if at else ()
    return (harness.owner(end),) if harness.owner(end).startswith("earth lug, ") else ()


def tips(number, wires):
    """What is on the ends of coloured wires that have no plug yet: a contact each, or the bare strands: [(colour, thickness, points)]."""
    out = []
    for colour, thick, line, n, on in wires:
        for side in (0, 1):
            if colour and not on[side] and (has := fitted(n, side, number)) != "plug":
                a, b = (line[0], line[min(3, len(line) - 1)]) if side == 0 else (line[-1], line[max(-4, -len(line))])
                out.append((METAL, 1.4 if has == "contacts" else .7 * thick, np.array([a, a + (a - b) / np.linalg.norm(a - b) * 6.0])))
    return out


def drawn_out(line, first, last):
    """A row of points whose two ends stand so far beside their place, as the plugs on them do: the wire goes along, less and less, and lies as it did from EASES on."""
    for off in (first, last):                                               # after both rounds it runs the old way again
        if np.any(off):
            gone = np.r_[0, np.linalg.norm(np.diff(line, axis=0), axis=1).cumsum()]
            to = min(EASES, .7 * gone[-1])
            fine = np.linspace(0, to, 40)
            near = np.column_stack([np.interp(fine, gone, line[:, k]) for k in range(3)])
            line = np.concatenate([near + np.outer(.5 + .5 * np.cos(math.pi * fine / to), off), line[gone > to + .5]])
        line = line[::-1]
    return line


def empties(p):
    """The sockets of a picture that stay empty though its step works on their board, because the words say so or their plug hangs beside them: [(which board, the name beside it, where, the step that fills it, or None)]."""
    import cables
    text, out, said = harness.data("cables"), [], {q for part in re.findall(r"[^.;]*\bstays? empty\b[^.;]*", p["step"]["do"]) for q in re.findall(r"'([^']+)'", part)}
    mine = {n for x in p["lines"] for n in x["names"]}
    for thing in dict.fromkeys(c["ends"][side] for c in harness.harness().values() for side in (0, 1)):
        own, board = harness.owner(thing), text["thing"].get(thing, {}).get("board")
        if not board or own not in {*p["old"], *p["new"]} or not (own in p["adds"] or any(e["now"] and e["thing"] == thing for x in p["lines"] for e in x["ends"])):
            continue
        for ref, (_, at, long) in harness.sockets(own).items():
            name = " ".join(cables.printed(text, board, ref))
            its = [(n, side) for n, c in harness.harness().items() for side in (0, 1) if c["ends"][side] == thing and ref in harness.places([n], side)]
            when = [k for n, side in its if (k := harness.history()[0].get(n, (0, (None, None)))[1][side]) is not None]
            waits = any(q["thing"] == own and set(q["cables"]) & set(its) and not plugged_in(n, p["number"]) and n in {*p["old"], *p["new"]} for n, q in board_plugs().items())
            if name in said and when and min(when) < p["number"]:
                raise SystemExit(f"step {p['number']}: its words leave '{name}' of the {thing} empty, and step {min(when) + 1} plugs something in there")
            if name in said or waits and not {n for n, _ in its} & mine:
                out.append((own, name, at + long / 2, min(when) + 1 if when else None))
    return out


@lru_cache(maxsize=None)
def walls(name):
    """What a thing hides others with: its solids, each with its box."""
    boxes_ = lambda s: (lambda b: np.array([[getattr(q, c)() for c in "XYZ"] for q in (b.CornerMin(), b.CornerMax())]))(fit._box(s))
    return [(solids.Probe(s), *boxes_(s)) for s in (things() if name in solids.joints() else {name: solid(name)})[name]]       # a joint with its sockets, which solid() leaves out


def hidden_by(p, name, among):
    """Which of the points of a plug or a lug each of these things hides in a picture: {thing: [whether]}."""
    d = np.array(p["step"]["see"], float)
    d, off = d / np.linalg.norm(d), p["new"].get(name, np.zeros(3))
    points = points_of(name)[::max(1, len(points_of(name)) // 24)]
    points, out = points + .05 * (points_of(name).mean(axis=0) - points) + off, {}
    for n in among:
        hits = np.zeros(len(points), bool)
        for probe, lo, hi in walls(n):
            for k, q in enumerate(points - p["new"].get(n, np.zeros(3))):
                with np.errstate(divide="ignore", invalid="ignore"):
                    a, b = (lo - q) / d, (hi - q) / d
                if not hits[k] and np.nanmin(np.maximum(a, b)) > max(0.0, np.nanmax(np.minimum(a, b))):
                    hits[k] = not probe.free(q, d)
        if hits.any():
            out[n] = hits
    return out


def in_sight(p):
    """The picture with each thing that hides a labelled plug as a pale outline instead, so that one sees the plug through it."""
    gone, lost = [], []
    for name in labelled_plugs(p):
        hides = hidden_by(p, name, [n for n in dict.fromkeys((*p["old"], *p["new"])) if n != name and n not in gone and not n.startswith("screws, ") and not laid_wire(n)])
        while hides and 1.0 - np.any(list(hides.values()), axis=0).mean() < SEEN:
            most = max(hides, key=lambda n: hides[n].sum())
            hides.pop(most)
            gone.append(most)
    return p | dict(old=[n for n in p["old"] if n not in gone], new={n: w for n, w in p["new"].items() if n not in gone}, blue=[n for n in p["blue"] if n not in gone], ghost=p["ghost"] + gone)


def labelled_plugs(p):
    """The plugs and lugs of a picture that have a label: name -> its words."""
    out = {}
    for x in p["lines"]:
        for side, end in enumerate(x["ends"]):
            if x["strands"] and (x["laid"] or end["now"]) and plug_at(p, x, side) is not None:
                name = next((n for n, q in board_plugs().items() if (x["names"][0], side) in q["cables"]), harness.owner(end["thing"]))
                name = name if name in {*p["old"], *p["new"]} else board_plugs()[name]["place"]
                out[name] = f"{x['title']}, at {end['said']}"
    return out


@lru_cache(maxsize=None)
def bodies(name):
    """A thing's solids as solid() has them, a joint as a plain cylinder: each to be asked, and the middle of its box."""
    return [(solids.Probe(s), np.mean([[getattr(q, c)() for c in "XYZ"] for q in (b.CornerMin(), b.CornerMax())], axis=0)) for s in solid(name) for b in (fit._box(s),)]


def on_it(name, point, see):
    """Whether one who looks from there sees the thing at this point, or before or behind it."""
    d = np.array(see, float) / np.linalg.norm(see)
    return any(not probe.free(point + 1000.0 * d, -d) for probe, _ in bodies(name))


def in_view(p, name, point):
    """Whether the eye of a picture meets this thing first at a place of the picture, nothing before it."""
    d = np.array(p["step"]["see"], float) / np.linalg.norm(p["step"]["see"])
    met = [(gone, n) for n in {*p["old"], *p["new"]} for probe, _ in bodies(n) if not probe.free(point + 1000.0 * d - p["new"].get(n, np.zeros(3)), -d) for gone in [min(probe._ray.WParameter(i) for i in range(1, probe._ray.NbPnt() + 1))]]
    return bool(met) and min(met)[1] == name


@lru_cache(maxsize=None)
def _aim(picture, name):
    p = next(p for p in pictures() if p["name"] == picture)
    base, see, drawn = name.partition(", room for")[0], p["step"]["see"], {*p["old"], *p["new"], *p["ghost"]}
    off = p["new"].get(base, sum(legs(p["step"]["way"][k])) if (k := order.like(name, p["step"].get("way", {}))) else np.zeros(3))         # the room beside a plug goes along with its board, a piece of a part with that
    middle = np.mean([corners(name).min(0), corners(name).max(0)], axis=0)
    if base != name:                                                        # beside the end of the light where its plug goes in, not in the air
        its = corners(base)
        near = its[np.argsort(np.linalg.norm(its - middle, axis=1))[:4]].mean(axis=0)
        return near + .04 * (its.mean(axis=0) - near) + off if base in drawn else None
    if name in drawn:
        there = [middle] if on_it(name, middle, see) else [q for _, q in bodies(name) if on_it(name, q, see)] or points_of(name)       # beside its middle, where it bends or is a ring
        best = min(there, key=lambda q: np.linalg.norm(q - middle)) + off
        if not in_view(p, name, best):                                      # something stands before it: the nearest place of it that one sees well
            d = np.array(see, float) / np.linalg.norm(see)
            faces = [q + off for probe, _ in bodies(name) for f in solids.faces(probe.shape) for q, out in probe.samples(f) if out @ d > .2]
            u = np.linalg.svd(d[None])[2][1:]                               # across the picture
            round_ = lambda q, r: all(in_view(p, name, q + r * (math.cos(t) * u[0] + math.sin(t) * u[1])) for t in np.arange(6) * math.pi / 3)
            open_ = sorted((q for q in faces if in_view(p, name, q)), key=lambda q: np.linalg.norm(q - best))
            best = next((q for r in (4.0, 2.0, .5, 0.0) for q in open_ if round_(q, r)), best)       # rather on its open face than through a hole in what stands before it
        return best
    return middle + off if any(on_it(n, middle + off - p["new"].get(n, np.zeros(3)), see) for n in drawn if not n.startswith("screws, ")) else None       # a piece of what is drawn


def aim(p, name):
    """Where the line of a thing's label ends: on the thing. None where nothing is drawn there."""
    return _aim(p["name"], name)


def told_apart(p):
    """What a picture would tell wrongly, in words: a plug that stands in its socket before it is plugged in, a label for what is not there."""
    out = [f"{n} stands in its socket, and is not plugged in yet" for n, q in board_plugs().items() if n in p["new"] and q["thing"] in {*p["old"], *p["new"]} and not plugged_in(n, p["number"]) and gap(n) + p["new"][n] @ q["out"] < CLEARS - .1]
    out += [f"{n} stands in its socket, and is not plugged in yet" for n, q in board_plugs().items() if n in p["old"] and n not in p["new"] and q["thing"] in {*p["old"], *p["new"]} and not plugged_in(n, p["number"])]
    out += [f"the label {said!r} ends on no part" for n, said in p["label"].items() if aim(p, n) is None]
    return out


def unshown_plugs():
    """Which steps plug something in that none of their pictures shows: in words. Only cables whose way is drawn: a tool's own are parts of it, and the bench cameras' have none."""
    out, drawn = [], {e for q in board_plugs().values() for e in q["cables"]}
    for p in pictures():
        if p.get("close") or len(p["shots"]) == 1:
            for x in p["lines"]:
                for side, end in enumerate(x["ends"]):
                    if end["now"] and (x["names"][0], side) in drawn and harness.laid().get(x["names"][0]) and not end["thing"].startswith(("power box", "Jetson")) and not (x["strands"] and end["points"]):
                        out.append(f"step {p['number']}: {x['title']} is plugged in at {end['said']}, and its picture does not show it")
    return out


def unnamed_screws():
    """Which steps put in a screw that none of their pictures shows: in words. One from an earlier step's bag counts where it goes in."""
    out, rows = [], [(n, row) for n, bag in bags().items() for row in bag]
    for p in records():
        late_, shown, there = p["step"].get("bag", []), Counter(), Counter()
        for n, (size, long, _, count, what, how) in rows:
            waits = any({what, how["of"]} & set(q["step"].get("bag", [])) for q in records()[n:])
            if n == p["number"] and not waits or n < p["number"] and {what, how["of"]} & set(late_):
                there[size, long] += count
        for shot in p["shots"]:
            for n in (p | shot)["screws"]:
                shown.update((every_screw()[n]["size"], round(float(np.linalg.norm(np.subtract(b, a))))) for a, b, _ in every_screw()[n]["rods"][::2])
        if shown != there:
            out.append(f"step {p['number']}: it takes {dict(there)}, and its picture shows {dict(shown)}")
    return out


# ---------------------------------------------------------------- the cables of a step: how they are drawn over its picture

WIRE = 9                                # px: a cable's line in the key of the colours
NEAR = 84                               # px round a cable that the labels of the screws keep clear of, as its own labels stand there
CLEAR = 16                              # px of clear paper round a cable's label
ROOM = 0, 110, 220, 330                 # px: so near an end that has no label yet another end's label costs; tried one after the other
HIDES = 500                             # what a label costs that lies wholly on the grey of the arm, in px of pointer
SPARE = "spare: the pattern", "spare: wire clips and boards"      # which lines of CAD/mounts.py the page on spare threads shows; the others are the skin's, covered, or no pair 38 apart
APART = 38.0                            # mm between two of them, on every part alike (docs/developments_plans/ADR-008-spare_mounting_points)
AROUND = 60                             # px round an end that no label covers: one has to see where it is
ONE = 6.0                               # mm: the two ends of a pair that lie nearer together have one pointer, and so have more than two
DOT_AIR, DOT_BACK = 16.0, 160           # px: so far from another coloured cable stands the dot of a cable's end, and so far back along its wire it may go for that
RIM = 30                                # px: a cable that leaves the picture ends so far from its edge
PAIR = 14                               # px between the count of some screws and how they are tightened, where the two stand as one block
ASTRAY = 300                            # px: a screw's label rather lies on a spare hole than so much farther off
ALONG = 8                               # what a mm of pointer over a cable costs, against one over anything else
PAST = 40, 10, 8                        # px: what a black line costs that a pointer crosses, and each bit of its way, 3 px long, over something blue and over one of our boards: it goes past them where it can


# ---------------------------------------------------------------- the pictures

def shapes_of(name):
    """A thing's solids where it is on the arm. A place on a drawn part, as a lobe of the tool plate, is known by its outline in arm/bought.toml: a label may point there."""
    shape = things()[name] if name in things() else board_plugs()[name]["solids"] if name in board_plugs() else fit.everything()[0][name]
    return [solids.own_board(dict(board=shape))] if isinstance(shape, tuple) else shape


@lru_cache
def corners(name):
    """The corners of a thing's box where it is on the arm, mm."""
    box = fit._box(write_steps.compound(shapes_of(name)))
    a, b = box.CornerMin(), box.CornerMax()
    return np.array([[x, y, z] for x in (a.X(), b.X()) for y in (a.Y(), b.Y()) for z in (a.Z(), b.Z())])


@lru_cache(maxsize=None)
def points_of(name):
    """The corner points of a thing where it is on the arm, mm."""
    return np.concatenate([np.array(points, float) for _, points in outlines(name)]) * .01


def camera(p):
    """The view's camera: from the step's side, near enough to see what it adds."""
    d = np.array(p["step"]["see"], float)
    d, z = d / np.linalg.norm(d), np.array([0, 0, 1.0 if d[2] >= 0 else -1.0])
    right = np.cross(z, d) / np.linalg.norm(np.cross(z, d))
    up = np.cross(d, right)
    flat = lambda q: np.column_stack([q @ right, q @ up])
    new = np.concatenate([*[flat(c) for n, w in p["new"].items() for c in (corners(n), corners(n) + w)], *[flat(q) for x in p["lines"] for q in x["strands"]]])
    every = np.concatenate([new, *[flat(corners(n)) for n in p["old"]]])
    tall = lambda q: max(np.ptp(q[:, 1]), np.ptp(q[:, 0]) * SIZE[1] / SIZE[0])
    drawn = lambda o: [q for x in o["lines"] for q in x["strands"]] if "near" not in o["step"] else []
    if p.get("close"):                                                      # the wires by themselves: their ends, and where they are held
        its = [n for n in p["blue"] if not n.startswith("screws")] + [h for h, _ in p["step"].get("groove", {}).values()]
        new = np.concatenate([*[flat(at[None]) for _, _, at, _ in empties(p)], *[flat(corners(n) + p["new"].get(n, np.zeros(3))) for n in its], *[flat(np.array(e["points"])) for x in p["lines"] for e in x["ends"] if e["points"] and (x["laid"] or e["now"])]])
        at = (new.min(0) + new.max(0)) / 2
        return dict(direction=d.tolist(), up=z.tolist(), target_mm=(at[0] * right + at[1] * up).tolist(), extents=float(max(np.ptp(new[:, 1]) / .54, np.ptp(new[:, 0]) * SIZE[1] / SIZE[0] / .7, LEAST * .7)) / 10)
    if drawn(p):                                                            # one frame for all of a section's cables seen from here
        new = np.concatenate([flat(q) for o in pictures() if (o["page"], o["step"]["see"], o["links"]) == (p["page"], p["step"]["see"], p["links"]) for q in drawn(o)])
        at = (new.min(0) + new.max(0)) / 2
        return dict(direction=d.tolist(), up=z.tolist(), target_mm=(at[0] * right + at[1] * up).tolist(), extents=float(tall(new) / .7) / 10)
    if "near" in p["step"]:
        new = np.concatenate([flat(corners(n)) for n in dict.fromkeys((*p["old"], *p["new"], *p["step"].get("label", {}))) if order.like(n, p["step"]["near"])])
    whole, near = tall(every) / .7, max((1.7 if len(p["shots"]) > 1 else 1.5 if "near" in p["step"] else CLOSE) * tall(new), LEAST * (.7 if "near" in p["step"] else 1))
    middle = (every if whole <= near else new)
    at = (middle.min(0) + middle.max(0)) / 2
    return dict(direction=d.tolist(), up=z.tolist(), target_mm=(at[0] * right + at[1] * up).tolist(), extents=float(min(whole, near)) / 10)


@lru_cache(maxsize=None)
def outlines(name):
    return [outline(s) for s in shapes_of(name)]


def outline(shape):
    """A drawn shape in numbers that do not depend on who wrote its file or when: how many faces it has, and its corner points to 0.01 mm."""
    faces, points, e = 0, [], TopExp_Explorer(shape, TopAbs_FACE)
    while e.More():
        faces += 1
        e.Next()
    e.Init(shape, TopAbs_VERTEX)
    while e.More():
        p = BRep_Tool.Pnt_s(TopoDS.Vertex(e.Current()))
        points.append((p.X(), p.Y(), p.Z()))
        e.Next()
    return faces, sorted({tuple(p) for p in steady(points)})


def steady(x, step=.01):
    """Numbers in whole steps, so that a last digit that comes out differently does not count. The odd bit keeps round sizes off the edge between two steps."""
    return np.floor(np.asarray(x, float) / step + .3217).astype(int).tolist()


@lru_cache(maxsize=None)
def seen(name):
    """Changes with a picture's shapes and view, and with nothing else: not with the program that wrote a STEP file, the folder or the day."""
    p = next(p for p in pictures() if p["name"] == name)
    cam = camera(p)
    return hashlib.md5(repr((steady(cam["direction"], .001), steady(cam["up"], .001), steady(cam["target_mm"], .1), steady(cam["extents"], .1), sorted(p["blue"]),
                             [(n, steady(p["new"].get(n, np.zeros(3))), outlines(n)) for n in sorted({*p["old"], *p["new"]})], *([[(n, outlines(n)) for n in p["ghost"]]] if p["ghost"] else []), *([[(c, t, steady(q[::8], .1)) for c, t, q in p["wires"]]] if p["wires"] else []))).encode()).hexdigest()


def mark(steps):
    """Changes with what the pictures of some steps show."""
    return hashlib.md5(repr([(q["name"], seen(q["name"]), *([steady([x for c in harness.strand(p["step"]["strand"]["through"])[1] for w in c["wires"] for x in w], 1)] if "strand" in p["step"] else [])) for p in steps if "see" in p["step"] for q in (p | shot for shot in p["shots"])]).encode()).hexdigest()


# ---------------------------------------------------------------- the spare threads

@lru_cache
def spare_threads(part):
    """The threads of a part that no step uses: [(where, the way a screw goes in, whether a foot of the skin sits on it)]. The skin's own list of screws says which."""
    import mounts
    if str(solids.CAD / "skin") not in sys.path:
        sys.path.insert(0, str(solids.CAD / "skin"))
    from try_skin import outside
    skin = [(np.array(at, float), np.array(way, float)) for *_, screws_of in outside.kf.SECTIONS.values() for at, way in screws_of()]
    out = []
    for name, what, thread, _, _, way, places in mounts.MOUNTS:
        if name == part and thread == "M3" and what[0] in SPARE:
            way = np.array(way, float)
            for at in np.array(places, float):
                out.append((at, way, any(w @ way > .99 * np.linalg.norm(w) and -12 < (q - at) @ way < 1 and np.linalg.norm(np.cross(q - at, way)) < .3 for q, w in skin)))
    return out


def spare_view(s):
    """What a picture of spare threads shows and where its camera stands: straight over the face, so that a distance is as long as it is."""
    here = list(dict.fromkeys([*records()[-1]["old"], *records()[-1]["new"]]))
    if lost := [n for n in s["with"] if not any(order.like(h, [n]) for h in here)]:
        raise SystemExit(f"spare threads, {s['title']}: nothing on the arm is called {lost}")
    away = -spare_threads(s["part"])[0][1]
    up = np.array([1.0, 0, 0] if away[2] else [0, 0, 1.0])
    right = np.cross(up, away)
    of = corners(s["part"])
    flat = np.column_stack([of @ right, of @ up])
    at = (flat.min(0) + flat.max(0)) / 2
    tall = max(np.ptp(flat[:, 1]), np.ptp(flat[:, 0]) * SIZE[1] / SIZE[0]) / .86
    return dict(name=spare_name(s), old=[s["part"], *(h for h in here if order.like(h, s["with"]))], new={}, blue=[], ghost=[], wires=[]), dict(direction=away.tolist(), up=up.tolist(), target_mm=(at[0] * right + at[1] * up).tolist(), extents=tall / 10)


def spare_name(s):
    return "spare-threads-" + s["part"].replace(" ", "-")


def spare_mark(sides):
    """Changes with what the pictures of the spare threads show."""
    return hashlib.md5(repr([(sorted((n, outlines(n)) for n in p["old"]), steady(cam["target_mm"], .1), steady(cam["extents"], .1), [(steady(at, .1), taken) for at, _, taken in spare_threads(s["part"])]) for s in sides for p, cam in [spare_view(s)]]).encode()).hexdigest()


def spare_picture(s, to):
    """A face of the arm with its spare threads: blue what is free, white with a ring what a foot of the skin sits on, and between two of them how far apart they are."""
    import manual_annotate as ma
    import manual_draw
    from PIL import Image, ImageDraw
    p, view = spare_view(s)
    manual_draw.draw(p, view, SIZE, to)
    img, cam = Image.open(to).convert("RGB"), json.loads(to.with_name(to.name + ".json").read_text(encoding="utf-8"))
    ink, big = ma.recolour(img), 4                                          # the marks are drawn so many times as large and then made smaller
    over_ = Image.new("RGBA", [big * k for k in SIZE], (0, 0, 0, 0))
    pen, at = ImageDraw.Draw(over_), [(np.array(ma.to_px(cam, q)), taken) for q, _, taken in spare_threads(s["part"])]
    r = max(9.0, 2.75 * cam["px_per_mm"])                                   # as large as a screw's head
    for q, taken in at:
        pen.ellipse([*(big * (q - r)), *(big * (q + r))], fill=(255, 255, 255, 255) if taken else (*ma.COLOURS["blue"], 255), outline=(*ma.COLOURS["blue"], 255), width=int(big * 4))
    own = [q for q, *_ in spare_threads(s["part"])]
    a, b = next((i, j) for i in range(len(own)) for j in range(len(own)) if i != j and not at[i][1] and not at[j][1] and abs(np.linalg.norm(own[i] - own[j]) - APART) < .01)
    along = (at[b][0] - at[a][0]) / np.linalg.norm(at[b][0] - at[a][0])
    aside = np.array([-along[1], along[0]])
    aside = aside if aside @ (np.array(SIZE) / 2 - at[a][0]) > 0 else -aside      # into the picture, not out of it
    for q in (at[a][0], at[b][0]):
        pen.line([*map(tuple, big * np.array([q + aside * (r + 4), q + aside * (r + 40)]))], fill=(*ma.RED, 255), width=big * 3)
    pen.line([*map(tuple, big * np.array([at[a][0] + aside * (r + 30), at[b][0] + aside * (r + 30)]))], fill=(*ma.RED, 255), width=big * 3)
    img.paste(over_.reduce(big), (0, 0), over_.reduce(big))
    draw, font, text = ImageDraw.Draw(img), ma.font(ma.PILL_SIZE), f"{APART:g} mm"
    middle = (at[a][0] + at[b][0]) / 2 + aside * (r + 30)
    wide = draw.textlength(text, font=font)
    x, y = middle + aside * (28 if abs(aside[1]) > .5 else 16 + wide / 2)
    draw.rectangle([x - wide / 2 - 6, y - 22, x + wide / 2 + 6, y + 22], fill=ma.BG)
    draw.text((x, y), text, font=font, fill=ma.RED, anchor="mm")
    img.save(to)


def spare_words(s):
    """One face on the page: what is said of it, its picture and what that shows."""
    threads = spare_threads(s["part"])
    free, held = sum(not t for *_, t in threads), sum(t for *_, t in threads)
    seen_from = "from above, the front of the arm at the top" if threads[0][1][2] else side(dict(see=(-threads[0][1]).tolist()))
    return [f"## {s['title']}", "", f"{order.words(s['text']).strip()}.", "", f"![{s['title']}, its spare threads]({spare_name(s)}.png)", "",
            f"*Seen {seen_from}. Blue: {free} free threads." + (f" White with a blue ring: {held} more that a foot of the skin sits on." if held else "") + "*", ""]


# ---------------------------------------------------------------- the page

def free_place(ink, wide, high, near, m=None):
    """The middle of the clear place for a label that lies nearest to a point of the picture, 16 px from its border where that leaves room; None if there is none. `m`: px of clear paper round it."""
    import manual_annotate
    m = m or manual_annotate.MARGIN + 2
    h, w = high + 2 * m, wide + 2 * m
    for border in (min(16, m), 0):
        full = np.pad(np.pad(np.asarray(ink, bool), m - border, constant_values=False), border, constant_values=True).astype(np.int32).cumsum(0).cumsum(1)
        full = np.pad(full, ((1, 0), (1, 0)))
        y, x = np.nonzero(full[h:, w:] - full[:-h, w:] - full[h:, :-w] + full[:-h, :-w] == 0)
        if len(x):
            break
    else:
        return None
    k = np.argmin((x + wide / 2 - near[0]) ** 2 + (y + high / 2 - near[1]) ** 2)
    return int(x[k] + wide // 2), int(y[k] + high // 2)


def labels(p, raw):
    """What stands in a picture: at its screws how many of which, and once how they are tightened. Each label in the clear place nearest to the screws."""
    import manual_annotate as ma
    from PIL import Image, ImageDraw
    if not p["screws"] and "turned" not in p["step"]:
        return []
    from scipy import ndimage
    img = Image.open(raw).convert("RGB")
    small, _ = ndimage.label(np.asarray(ma.recolour(img.copy()), bool), np.ones((3, 3)))
    small = np.isin(small, [k for k, box in enumerate(ndimage.find_objects(small), 1) if max(e.stop - e.start for e in box) < 40])       # the plate's spare holes
    ink = ma.recolour(img)
    bare, draw, cam, out = Image.fromarray(np.asarray(ink, bool) & ~small), ImageDraw.Draw(img), json.loads((raw.parent / (raw.name + ".json")).read_text(encoding="utf-8")), []
    for x in p["lines"]:                                                    # the cables come over the picture afterwards
        for points in x["strands"]:
            for to, wide in ((ink, NEAR), (bare, NEAR // 4)):
                ImageDraw.Draw(to).line([tuple(ma.to_px(cam, q)) for q in points], fill=1, width=wide)
    groups = {}
    for n in p["screws"]:
        g = every_screw()[n]
        for a, b, _ in g["rods"][::2]:                                      # each screw by its own length: what holds one thing may be of two
            groups.setdefault((g["size"], round(float(np.linalg.norm(np.subtract(b, a)))), tightened(n)), []).append((n, (np.add(a, b)) / 2))

    def put(near, *stack):
        """Labels that belong together, one under the other, as one block."""
        boxes = [(ma.pill_box if e["type"] == "pill" else ma.note_box)(draw, e)[0] for e in stack]
        sizes = [(x1 - x0, y1 - y0) for x0, y0, x1, y1 in boxes]
        wide, high = max(w for w, _ in sizes), sum(h for _, h in sizes) + PAIR * (len(stack) - 1)
        at = free_place(ink, wide, high, near)
        close, far = free_place(bare, wide, high, near, CLEAR), lambda q: math.hypot(q[0] - near[0], q[1] - near[1])
        if over_ := at is None or close and far(at) > far(close) + ASTRAY:       # nearer to a cable and on a spare hole, where there is no room elsewhere
            at = close
        if at is None:
            raise LookupError(f"{p['name']}: no clear place for \"{stack[0].get('text') or stack[0]['title']}\"")
        left, top = at[0] - wide // 2, at[1] - high // 2
        for e, (w, h) in zip(stack, sizes):
            e["at"] = [left + w // 2, top + h // 2] if e["type"] == "pill" else [left, top]
            top += h + PAIR
            out.append(e | (dict(over=True) if over_ else {}))
        for to in (ink, bare):
            ImageDraw.Draw(to).rectangle((left, at[1] - high // 2, left + wide, at[1] + high // 2), fill=1)
        return at

    paper, full = (ink.copy(), bare.copy()), None
    for order_ in itertools.permutations(groups.items()):                   # where one block took the only room another has, the other goes first
        ink, bare = (q.copy() for q in paper)
        out.clear()
        try:
            for (size, long, how), names in order_:
                near = ma.to_px(cam, np.mean([at + p["new"][f"screws, {n}"] for n, at in names], axis=0))
                title = (how.split(",")[0] if "N·m" in how else "BY HAND") + (", NO THREAD GLUE" if "no thread glue" in how else ", THREAD GLUE")
                count = dict(type="pill", text=f"{len(names)}x {size}x{long} SHCS", at=[0, 0])
                note = dict(type="note", title=title, lines=[f"{KEYS[every_screw()[names[0][0]]['rods'][0][2]]:g} mm hex key"], at=[0, 0])
                if len(groups) > 1:                                         # as one block: apart, a note may come to stand beside the other screws
                    put(near, note, count)
                else:
                    put(put(near, count), note)
            break
        except LookupError as lost:
            full = full or lost
    else:
        raise SystemExit(str(full))
    if "turned" in p["step"]:
        put((260, 120), dict(type="note", title="TURNED OVER", lines=[p["step"]["turned"]], at=[0, 0]))
    return out


def over(picture, p, cam):
    """The cables of a step laid over its picture, as they lie. At both ends of each its name and where that is."""
    import manual_annotate as ma
    from PIL import Image, ImageDraw
    from scipy import ndimage
    from scipy.spatial import ConvexHull
    img = Image.open(picture).convert("RGB")
    seen = np.asarray(img).astype(int)
    dark, blue = np.abs(seen - ma.BG).max(axis=2) > 40, seen[..., 2] - seen[..., 0] > 45
    spots, _ = ndimage.label(dark, np.ones((3, 3)))
    for k, box in enumerate(ndimage.find_objects(spots), 1):                # a label may lie on a spare hole of the plate, on nothing else
        if max(e.stop - e.start for e in box) < 30:
            dark[box] &= spots[box] != k
    plain = dark & ~blue                                                    # grey, what was there before: a label lies on it only where the paper has no room
    boards = Image.new("1", img.size)
    for n in dict.fromkeys(harness.owner(e["thing"]) for x in p["lines"] for e in x["ends"]):
        if isinstance(things().get(n), tuple) and n in {*p["old"], *p["new"], *p["ghost"]}:
            flat = np.array([ma.to_px(cam, q) for q in points_of(n) + p["new"].get(n, np.zeros(3))])
            ImageDraw.Draw(boards).polygon([tuple(q) for q in flat[ConvexHull(flat).vertices]], fill=1)
    cross = plain * PAST[0] + blue * PAST[1] + np.asarray(boards) * PAST[2]
    ink, edge, grey, text = Image.fromarray(blue).convert("1"), (45, 48, 52), (110, 112, 118), ma.font(26)
    on, px = ImageDraw.Draw(ink), lambda q: np.array(ma.to_px(cam, q), float)
    for label in p.get("labels", []):
        on.rectangle((ma.pill_box if label["type"] == "pill" else ma.note_box)(ImageDraw.Draw(img), label)[0], fill=1)

    many = len(p["lines"])
    fine, twice = Image.new("RGBA", (img.width * 2, img.height * 2)), lambda *v: tuple(2 * e for e in v)
    d = ImageDraw.Draw(fine)

    marks, off = [], set()                                                  # off: the ends that lie outside the picture, where a line has its label where it leaves it
    under = Image.new("1", img.size)
    if any(colour for colour, *_ in p["wires"]):                            # as they lie: drawn with the parts, and here laid over the picture
        layer = Image.open(OUT / (p["name"] + ".png.wires.png"))
        img.paste(layer, (0, 0), layer)
        there = np.asarray(layer)[..., 3]
        under = Image.fromarray(there > 128)
        ink.paste(1, (0, 0), Image.fromarray(ndimage.maximum_filter(there > 0, 2 * CLEAR + 1)))
        for x in p["lines"]:
            for side in (0, 1):
                tips = [px(q) for q in x["ends"][side]["points"]]
                if tips and (plug := plug_at(p, x, side)) is not None:
                    tips = [px(plug)]
                if len(tips) > 2 or len(tips) > 1 and np.linalg.norm(np.subtract(*x["ends"][side]["points"])) < ONE:
                    tips = [min(tips, key=lambda t: np.linalg.norm(t - np.mean(tips, axis=0)))] if len(tips) > 2 else [np.mean(tips, axis=0)]
                if tips and not all((t > 0).all() and (t < img.size).all() for t in tips):
                    off.add((x["title"], side))
                elif len(tips) == 1 and x["laid"] and plug_at(p, x, side) is None and not x["ends"][side]["state"].startswith("through") and min(*tips[0], *(np.array(img.size) - tips[0])) > 2 * RIM:       # not where it leaves with others: those are named as a bundle
                    tips = [off_the_others(x, tips[0], p["lines"], px)]
                if tips:
                    marks.append((x, side, [tuple(np.clip(t, RIM, np.array(img.size) - RIM)) for t in tips]))
    taken = Image.new("1", img.size)                                        # what a pointer keeps clear of
    block = ImageDraw.Draw(taken)
    for label in p.get("labels", []):
        block.rectangle((ma.pill_box if label["type"] == "pill" else ma.note_box)(ImageDraw.Draw(img), label)[0], fill=1)
    disc = lambda to, c, r, **how: to.ellipse(twice(c[0] - r, c[1] - r, c[0] + r, c[1] + r), **how)
    for x, side, tips in marks:
        for t in [] if (x["title"], side) in off else tips:
            block.ellipse((t[0] - 8, t[1] - 8, t[0] + 8, t[1] + 8), fill=1)

    def wrap(t, n):
        for whole in ("comes later", "connected later", "5 V", "the joint", "base joint", "shoulder joint", "elbow joint"):         # not parted at the end of a row
            t = t.replace(whole, whole.replace(" ", "\u00a0"))
        return [r.replace("\u00a0", " ") for r in textwrap.wrap(t, n)]

    signs, groups, held = [], {}, {}
    turn = {(x["title"], where): k for where in p["step"].get("groove", {}) for k, x in enumerate([x for x in p["lines"] if x.get("held") == where], 1)}       # the numbers its text gives them
    queue_ = lambda x: turn.get((x["title"], x.get("held")), 99)
    holes = set()
    for x, side, tips in marks:                                             # ends that leave the picture as one bundle, or sit in one lug, have one label
        end = x["ends"][side]
        if (x["title"], side) not in off and (its := soldered(p, x, side)):  # each hole of a bare board has its own
            holes.add((x["title"], side))
            signs += [dict(rows=[(f"{name}:", True, None, True)] + [(r, True, [colour], k == 0) for k, r in enumerate(wrap(what, 26))], tips=[tuple(px(at))], end=True) for name, what, colour, at in its]
            continue
        through, gone = end["state"].startswith("through"), (x["title"], side) in off
        if x.get("held") and (through or gone):                             # what was laid before and is only gripped here gets its name where it leaves the picture with others
            away = gone or any(min(q[0], q[1], img.width - q[0], img.height - q[1]) < 2 * RIM for q in tips)       # so near the edge it is one of those that leave
            rim = int(np.argmin([tips[0][0], tips[0][1], img.width - tips[0][0], img.height - tips[0][1]])) if away else None
            held.setdefault(("rim", rim) if away else (end["state"], side), []).append((x, side, tips))
        elif x["laid"] or end["now"] and not gone:                          # of a cable that was there before, only the end that is plugged now
            if gone:
                groups[x["title"], side] = [(x, side, tips)]
            else:                                                           # one label for all that goes into one plug, or sits in one lug
                groups.setdefault((end["state"], side) if through else ("at", end["thing"], end["at"] or end["thing"].startswith("earth lug") or tuple(round(v / 8) for v in tips[0])), []).append((x, side, tips))
    named = set()
    for key, group in sorted(held.items(), key=lambda e: -len(e[1])):       # the largest bundles first, until each has its name once
        if {x["title"] for x, *_ in group} - named:
            named |= {x["title"] for x, *_ in group}
            groups[key] = group
    for x, side, tips in marks:                                             # plugged in outside the picture: its name where it leaves
        if (x["title"], side) in off and not any(x is y for group in groups.values() for y, *_ in group):
            groups[x["title"], side] = [(x, side, tips)]
    if lost := [f"{x['title']}, {x['ends'][side]['said']}" for x in p["lines"] if x["strands"] for side in (0, 1) if x["ends"][side]["points"] and (x["laid"] and not x.get("held") or x["ends"][side]["now"] or x.get("held") and not x["ends"][side]["state"].startswith("through"))
                and (x["title"], side) not in off and (x["title"], side) not in holes and not any(x is y and side == at for group in groups.values() for y, at, _ in group)] + [f"{x['title']}, held" for x in p["lines"] if x.get("held") and x["strands"] and not any(x is y for group in groups.values() for y, *_ in group)]:
        raise SystemExit(f"{p['name']}: a coloured wire ends without a name: {'; '.join(lost)}")
    has = {(x["title"], w[3]) for x in p["lines"] for w in x["wires"] if any(title == x["title"] for title, _ in holes)}
    has |= {(x["title"], colour) for group in groups.values() for x, side, _ in group for colour in [*x["colours"], *(c for _, c in also(x)), *(harness.SHADE[harness.harness()[n]["drawn"]] for n, *_ in x["ends"][side]["apart"])]}
    if lost := {w[4] for x in p["lines"] for w in x["wires"] if (x["title"], w[3]) not in has and any((q > 0).all() and (q < img.size).all() for q in map(px, w[1]))}:
        raise SystemExit(f"{p['name']}: a coloured wire that no label names: {'; '.join(sorted(lost))}")
    for x, side, tips in (e for group in groups.values() for e in group):   # a dot only where a label points: one without a name looks like the end of whatever crosses it
        for t in [] if (x["title"], side) in off else tips:
            disc(d, t, 6, fill=edge)
    for key, group in groups.items():
        if key[0] == "at":
            signs.append(dict(rows=plug_rows(p, [(x, side) for x, side, _ in group], queue_, wrap), tips=group[0][2]))
            for x, side, _ in group:
                signs += parted(x, side, px, wrap)
            continue
        rows, through, row = [], str(key[0]).startswith("through"), str(key[0]).startswith(("through", "rim"))
        lie = sorted([(t, x, side) for x, side, tips in group for t in tips], key=lambda e: e[0]) if row else []
        single = len(lie or group) == 1
        outer = (lie[0][0], lie[-1][0]) if lie else ()
        if len(lie) > 1:                                     # a round bundle: they are named in the order in which they go into the hold
            lie = sorted({x["title"]: (t, x, side) for t, x, side in lie}.values(), key=lambda e: queue_(e[1]))
            rows.append((heading(key) + ":" if through else "On from here:", True, None, True))
        elif not single:
            rows.append((key[0] + ":", True, None, True))
        said, into = set(), {}
        if through and lie and not any(x.get("held") for _, x, _ in lie):    # not counted in a list: those that go into one plug behind the joint in one row
            for _, x, side in sorted(lie, key=lambda e: e[1]["title"]):
                into.setdefault((x["ends"][side]["said"], x["ends"][side]["at"]), []).append((x, side))
            for its in into.values():
                x, side = its[0]
                socket = re.search(r'"([^"]+)"', x["ends"][side]["at"])
                name = together([short(x["title"]) for x, _ in its])
                far = ("to " if side else "from ") + x["ends"][side]["said"] + (f', "{socket[1]}"' if socket else "")
                its_colours = list(dict.fromkeys(c for x, _ in its for c in x["colours"]))
                rows += [(r, k < len(wrap(name, 34)), its_colours, k == 0) for k, r in enumerate([*wrap(name, 34), *wrap(far, 34)])]
                rows += [(r, True, [colour], k == 0) for x, _ in its for n, colour in also(x) for k, r in enumerate(wrap(short(n), 34))]
        for x, side in [] if into else [(x, side) for _, x, side in lie] or [(x, side) for x, side, _ in group]:
            beside = [(r, True, [colour], k == 0) for n, colour in also(x) for k, r in enumerate(wrap(short(n), 26 if single else 38))]
            if x.get("held") or x["title"] in said:
                rows += [(r, True, x["colours"], k == 0) for k, r in enumerate(wrap((f"{queue_(x)}. " if queue_(x) < 99 else "") + x["title"], 26 if single else 38))] + beside
                continue
            said.add(x["title"])
            end, name = x["ends"][side], wrap(x["title"], 26 if single else 38)
            way = ("to " if side else "from ") + end["said"]
            at = "" if end["thing"] == "power box" else end["at"]           # it stands outside the picture: its terminals are in the text
            if not x["laid"]:
                other = x["ends"][1 - side]
                more = [*wrap(at, 30), *wrap(("from " if side else "to ") + other["said"], 30)] if single else []
            elif single:
                more = [*wrap(way + (", " + heading((end["state"], side)) if through else dict(later=", comes later", waits=", connected later").get(end["state"], "")), 26), *wrap(at, 30)]
            else:
                more = wrap(way + (f", {at}" if at else ""), 38) if through else []
            rows += [(r, k < len(name), x["colours"], k == 0) for k, r in enumerate([*name, *more])] + beside
        if through and (still := {fitted(n, side, p["number"]) for x, side, _ in group for n in x["names"]} - {"plug"}):       # what is on their ends behind the joint
            bare = [short(x["title"]) for x, side, _ in group if fitted(x["names"][0], side, p["number"]) == "bare"]
            rows += [(r, False, None, k == 0) for k, r in enumerate(wrap("contacts on, no housing yet" + (f"; {' and '.join(dict.fromkeys(bare))} bare" if bare else "") if "contacts" in still else "bare", 30))]
        signs.append(dict(rows=rows) | (dict(tips=group[0][2]) if single or not row else dict(outer=outer)))
        if key not in held.keys():
            for x, side in {(x["title"], side): (x, side) for x, side, _ in group}.values():
                signs += parted(x, side, px, wrap)
    for g in signs:
        if "end" in g:
            disc(d, g["tips"][0], 6, fill=edge)
    for name, said in p["label"].items():                                   # a thing's name, at its middle
        middle = aim(p, name)
        signs.append(dict(rows=[(r, True, None, k == 0) for k, r in enumerate(wrap(said, 26))], tips=[tuple(px(middle))]))
        x, y = px(middle)
        on.ellipse((x - AROUND / 2, y - AROUND / 2, x + AROUND / 2, y + AROUND / 2), fill=1)
    for _, name, at, when in empties(p) if p["lines"] else []:              # a socket that stays empty says so
        if (np.array(px(at)) > RIM).all() and (np.array(px(at)) < np.array(img.size) - RIM).all():
            x, y = px(at)
            on.ellipse((x - AROUND / 2, y - AROUND / 2, x + AROUND / 2, y + AROUND / 2), fill=1)
            disc(d, (x, y), 6, fill=edge)
            signs.append(dict(rows=[(f"{name}:", True, None, True)] + [(r, False, None, False) for r in wrap("stays empty" + (f" until step {when}" if when else ""), 26)], tips=[(x, y)]))
    for g in signs:
        g["size"] = int(max(d.textlength(r, font=text) for r, *_ in g["rows"])) + 44, 34 * len(g["rows"]) + 20
        if "outer" in g:                                                    # its pointer starts at the outer ring that has the shorter way
            g["tips"] = [min(g["outer"], key=lambda t: clear_place(ink, plain, cross, np.asarray(taken), np.asarray(under), *g["size"], [t], [], 0)[0])]
    found = []
    for room in ROOM:
        for turn_ in ((0, -1), (0, 1), (1, 0), (-1, 0)):                    # from the bottom, the top, the left, the right
            now, busy, lines_, places = ink.copy(), taken.copy(), under.copy(), []       # a pointer crosses a cable or another pointer, but does not run along it
            on, block, along = ImageDraw.Draw(now), ImageDraw.Draw(busy), ImageDraw.Draw(lines_)
            queue, whole = sorted(signs, key=lambda g: float(np.mean(g["tips"], axis=0) @ turn_)), 0.0
            for i, g in enumerate(queue):
                cost, place = clear_place(now, plain, cross, np.asarray(busy), np.asarray(lines_), *g["size"], g["tips"], [t for o in queue[i + 1:] for t in o["tips"]], room)
                if place is None:
                    break
                (wide, high), (x0, y0) = g["size"], place
                feet = [np.clip(t, (x0 + 12, y0 + 12), (x0 + wide - 12, y0 + high - 12)) for t in g["tips"]]
                places.append((g, place, feet))
                whole += cost
                for to in (on, along):
                    for t, f in zip(g["tips"], feet):
                        to.line((*t, *f), fill=1, width=9)
                for to in (on, block):
                    to.rectangle((x0, y0, x0 + wide, y0 + high), fill=1)
            else:
                found.append((whole, places))
    if not found:
        raise SystemExit(f"{p['name']}: no clear places for the labels of its {many} cables")
    for g, place, feet in min(found, key=lambda q: q[0])[1]:
        g["at"], g["feet"] = place, feet
    for g in signs:
        for t, f in zip(g["tips"], g["feet"]):
            d.line(twice(*(np.array(t) + (f - t) / np.linalg.norm(f - t) * 13), *f), fill=grey, width=5)
    for g in signs:
        (wide, high), (x0, y0) = g["size"], g["at"]
        d.rounded_rectangle(twice(x0, y0, x0 + wide, y0 + high), 20, fill=(255, 255, 255), outline=edge, width=4)
        for k, (r, first, colour, begins) in enumerate(g["rows"]):
            if colour:                                                      # one bar beside all the rows of a cable
                ends = k + 1 == len(g["rows"]) or g["rows"][k + 1][3]
                for j, one in enumerate(colour):                             # as many as its wires have
                    d.rectangle(twice(x0 + 7 + 14 * j / len(colour), y0 + 10 + 34 * k + 4 * begins, x0 + 7 + 14 * (j + 1) / len(colour), y0 + 10 + 34 * (k + 1) - 4 * ends), fill=one)
            d.text(twice(x0 + 30, y0 + 27 + 34 * k), r, font=ma.font(52), fill=edge if first else grey, anchor="lm")
    fine = fine.resize(img.size, Image.LANCZOS)
    img.paste(fine, (0, 0), fine)
    img.save(picture)


def plug_at(p, x, side):
    """Where the plug on a cable's end stands in a picture, its middle, mm; None if it has none there."""
    if x["ends"][side]["state"].startswith("through"):
        return None
    name = next((n for n, q in board_plugs().items() if (x["names"][0], side) in q["cables"]), None)
    place = name and board_plugs()[name]["place"]
    there = {*p["old"], *p["new"]}
    if (lug := harness.owner(x["ends"][side]["thing"])).startswith("earth lug") and lug in there and fitted(x["names"][0], side, p["number"]) == "plug":
        return corners(lug).mean(axis=0) + p["new"].get(lug, np.zeros(3))
    return None if not name or name not in there and place not in there else corners(name).mean(axis=0) + p["new"].get(name, np.zeros(3))


def loose(p):
    """The coloured wires of a picture that end on nothing one can see, in words: neither a plug nor a lug, nor the thing they are fixed to. What comes from the box or the computer leaves the picture; an end that has only its contacts, or is bare,
    is drawn so and its label says it."""
    out, there = [], [n for n in dict.fromkeys((*p["old"], *p["new"])) if not n.startswith("screws")]
    for x in p["lines"]:
        for side, end in enumerate(x["ends"]):
            if not end["points"] or end["state"].startswith("through") or end["thing"].startswith(("power box", "Jetson")) or plug_at(p, x, side) is not None or fitted(x["names"][0], side, p["number"]) != "plug":
                continue
            own = [n for n in there if n.startswith(harness.owner(end["thing"])) or "sensor" in n and "sensor" in end["thing"] or "switch" in n and "switch" in end["thing"]]
            if not all(any((corners(n).min(0) - REACHES < q).all() and (q < corners(n).max(0) + REACHES).all() for n in own) for q in np.array(end["points"])):
                out.append(f"{x['title']}, at {end['said']}")
    return out


def short(title):
    """A cable's name without from where to where it goes, as a label has it that says so itself."""
    return title if title.startswith("lights") else re.sub(r", ([^,]* )?to [^,]+$", "", title)


def together(names):
    """Cables that go the same way in one row: "CAN A, B and C"."""
    if len(names) > 1 and all(re.fullmatch(r"CAN [A-C]", n) for n in names):
        letters = sorted(n[-1] for n in names)
        return f"CAN {', '.join(letters[:-1])} and {letters[-1]}"
    return ", ".join(names)


def plug_rows(p, ends_, turn, wrap):
    """The label at a plug or a lug: first the socket's name, then what is in it, then from or to where; or that it is plugged in later, and in which step. [(text, whether dark, colours, whether a cable begins)]"""
    first, side = ends_[0]
    end, at = first["ends"][side], re.search(r'"([^"]+)"', first["ends"][side]["at"])
    open_ = end["state"] in ("later", "waits")
    rows = [(r, True, None, k == 0) for k, r in enumerate(wrap((at[1] if at else f"{end['said']}, {end['at'].removeprefix('its ')}" if end["at"] else end["said"].removeprefix("the ")) + ":", 26))]
    alike, more = {}, {("to " if at_ == 0 else "from ") + o["said"] + f", {o['at'].removeprefix('its ')}" * bool(re.fullmatch(r"J\d", o["said"])) for x, at_ in ends_ for o in [x["ends"][1 - at_]]}
    more |= {said for x, at_ in ends_ for _, said, _ in x["ends"][1 - at_]["apart"]}
    names = {x["title"]: short(x["title"]) for x, _ in ends_}
    names = {t: n if list(names.values()).count(n) == 1 else t for t, n in names.items()}       # two earth wires in one place keep their whole names
    if any(turn(x) < 99 for x, _ in ends_):                                 # with their numbers from the step's list, a row each
        counted = {x["title"] for x, _ in ends_ if turn(x) < 99}
        names = {t: short(t) if len({short(q) for q in names}) == len(names) else t for t in names}
        for x, _ in sorted([e for e in ends_ if turn(e[0]) < 99 or e[0]["title"] not in counted], key=lambda e: turn(e[0])):       # one that is held and plugged in here stands there once
            alike[f"{turn(x)}. {names[x['title']]}" if turn(x) < 99 else names[x["title"]]] = x["colours"]
    else:
        for x, _ in ends_:                                                  # the three CAN lines of a plug in one row
            alike.setdefault("CAN" if re.fullmatch(r"CAN [A-C]", names[x["title"]]) else x["title"], []).append(x)
        alike = {together([names[x["title"]] for x in its]): list(dict.fromkeys(c for x in its for c in x["colours"])) for its in alike.values()}
    alike |= {short(n): [colour] for x, _ in ends_ for n, colour in also(x)}
    for said, colours in alike.items():
        rows += [(r, True, colours, k == 0) for k, r in enumerate(wrap(said, 30))]
    if not open_ and len(more) == 1 and not first.get("held"):
        rows += [(r, False, rows[-1][2] if len(alike) == 1 else None, False) for r in wrap(more.pop(), 30)]
    on = fitted(first["names"][0], side, p["number"])
    if on != "plug":
        rows += [(r, False, None, False) for r in wrap(dict(contacts="contacts on, no housing yet", bare="bare")[on], 30)]
    if open_:
        when = harness.history()[0][first["names"][0]][1][side]
        if when is not None and when + 1 <= p["number"]:
            raise SystemExit(f"{p['name']}: a label says 'plugged in later, step {when + 1}' of {first['title']}, and that is not later")
        rows += [(r, False, None, k == 0) for k, r in enumerate(wrap((f"plugged in later, step {when + 1}" if when is not None else "plugged in later") + (f": {end['said']}" if at else ""), 30))]
    return rows


def listed(what):
    return " and ".join(filter(None, [", ".join(what[:-1]), what[-1]]))


def one_name(titles):
    """The CAN lines of one plug by one name: "CAN A, B and C, J1 to J2"."""
    way = {t[5:] for t in titles}
    return titles[0] if len(titles) == 1 else together([t[:5] for t in titles]) + way.pop() if len(way) == 1 else ", ".join(titles)


def also(x):
    """The cables in one plug with this one that neither its name nor its colours tell of: [(name, colour)]."""
    return [(n, colour) for n in x["names"][1:] if (colour := harness.SHADE[harness.harness()[n]["drawn"]]) not in x["colours"]]


def soldered(p, x, side):
    """The holes of a bare board in which the wires of a cable end: [(what is printed there, what goes in, its colour, where)]. Nothing where a plug takes them or one name is for all."""
    end, out = x["ends"][side], []
    if ' on "' not in end["at"] or end["thing"].startswith("power box") or not (x["laid"] and not x.get("held") or end["now"]) or end["state"] != "here" or plug_at(p, x, side) is not None:
        return []
    for n in x["names"]:
        its, names, colours = [w for w in x["wires"] if w[4] == n], harness.marks(n, side), harness.harness()[n]["colours"]
        if len(its) == len(names):
            out += [(name, short(n) + (f", {colour}" if colour else ""), w[3], w[1][-side]) for name, colour, w in zip(names, colours, its)]
        elif its:                                                           # a twisted pair is drawn as one
            out.append((" and ".join(names), short(n) + ": " + ", ".join(f"{colour} on {name}" for name, colour in zip(names, colours)), its[0][3], its[0][1][-side]))
    return out if len({name for name, *_ in out}) == len(out) else []


def parted(x, side, px, wrap):
    """A label for each cable that shares a plug with this one at its other end, and ends elsewhere here."""
    out = []
    for n, said, points in x["ends"][side]["apart"]:
        name, colour = wrap(n, 26), [harness.SHADE[harness.harness()[n]["drawn"]]]
        out.append(dict(rows=[(r, k < len(name), colour, k == 0) for k, r in enumerate([*name, *wrap(("to " if side else "from ") + said, 26)])], tips=[tuple(px(np.mean(points, axis=0)))], end=True))
    return out


def off_the_others(x, tip, lines, px):
    """Where the dot of a cable's end stands: at the end, or, where another coloured cable passes there, so far back along its own wire that it cannot be taken for the other's."""
    others = [np.array([px(q) for q in w[1]]) for o in lines if o["title"] != x["title"] for w in o["wires"]]
    if not others or not x["wires"]:
        return tip

    def air(q):                                                             # px to the nearest of the others
        out = np.inf
        for line in others:
            a, way = line[:-1], np.diff(line, axis=0)
            s = np.clip(((q - a) * way).sum(1) / np.maximum((way ** 2).sum(1), 1e-9), 0, 1)
            out = min(out, np.linalg.norm(a + s[:, None] * way - q, axis=1).min())
        return out

    if air(tip) >= DOT_AIR:
        return tip
    own = min((np.array([px(q) for q in w[1]]) for w in x["wires"]), key=lambda line: min(np.linalg.norm(line[0] - tip), np.linalg.norm(line[-1] - tip)))
    own = own if np.linalg.norm(own[0] - tip) < np.linalg.norm(own[-1] - tip) else own[::-1]
    gone = np.r_[0, np.linalg.norm(np.diff(own, axis=0), axis=1).cumsum()]
    steps = [np.array([np.interp(s, gone, own[:, k]) for k in (0, 1)]) for s in np.arange(0, min(DOT_BACK, gone[-1] / 3), 4)]
    return next((q for q in steps if air(q) >= DOT_AIR), max(steps, key=air))


def heading(key):
    """Where a cable leaves the picture, in words: (its state, 1 for its far end and 0 for its near one)."""
    return ("on through " if key[1] else "out of ") + harness.JOINTS[key[0].split()[1]]


def clear_place(ink, plain, cross, taken, under, wide, high, tips, others, room):
    """What it costs, px (`cross`: what each px of the picture costs a pointer), and the upper left corner of the clear place for a label from which every pointer reaches its tip past the other ends, pointers and labels, by a short way, and that leaves the ends still without a label (`others`) room for theirs."""
    m = CLEAR
    h, w = high + 2 * m, wide + 2 * m

    def covered(what):
        full = np.pad(np.pad(np.asarray(what, bool), m).astype(np.int32).cumsum(0).cumsum(1), ((1, 0), (1, 0)))
        return (full[h:, w:] - full[:-h, w:] - full[h:, :-w] + full[:-h, :-w])[::6, ::6]

    y, x = np.nonzero(covered(ink) == 0)
    if not len(x):
        return np.inf, None
    corner = np.column_stack([x, y]) * 6.0                                  # upper left, for each clear place
    feet = [np.clip(t, corner + 12, corner + (wide - 12, high - 12)) for t in tips]
    long = sum(np.linalg.norm(f - t, axis=1) for f, t in zip(feet, tips)) + HIDES * covered(plain)[y, x] / (h * w)
    for o in others:
        long = long + 4 * np.maximum(0, room - np.linalg.norm(np.clip(o, corner, corner + (wide, high)) - o, axis=1))
    best = np.inf, None
    for k in np.argsort(long):
        if long[k] >= best[0]:
            break
        cost = long[k]
        for f, t in zip(feet, tips):
            far = np.linalg.norm(f[k] - t)
            on = (np.array(t) + (f[k] - t) * np.linspace(min(19 / max(far, 19), 1), 1, max(int(far / 3), 2))[:, None]).astype(int)
            cost += np.inf if taken[on[:, 1], on[:, 0]].any() else ALONG * 3 * under[on[:, 1], on[:, 0]].sum() + cross[on[:, 1], on[:, 0]].sum()
        if cost < best[0]:
            best = cost, (int(corner[k, 0]), int(corner[k, 1]))
    return best


def colour_key(to):
    """What the colours of the lines mean: one picture, the same wherever cables are drawn."""
    import manual_annotate as ma
    from PIL import Image, ImageDraw
    sorts = [(n, s) for n, s in harness.data("wiring")["signal"].items()]
    img = Image.new("RGB", (1920, 90 * math.ceil(len(sorts) / 3) + 60), ma.BG)
    d, big, small, edge = ImageDraw.Draw(img), ma.font(32), ma.font(26), (45, 48, 52)
    for i, (n, s) in enumerate(sorts):
        x, y = 50 + 625 * (i % 3), 75 + 90 * (i // 3)
        d.line((x, y, x + 90, y), fill=edge, width=WIRE + 5)
        d.line((x + 2, y, x + 88, y), fill=harness.SHADE[s["drawn"]], width=WIRE)
        d.text((x + 115, y - 16), n, font=big, fill=edge, anchor="lm")
        d.text((x + 115, y + 20), "wires: " + ", ".join(s["colours"]) if s.get("colours") else "all else", font=small, fill=(110, 112, 118), anchor="lm")
    img.save(to)


def told(p):
    """The cables of a step in words, a line for each: what it lays, from where to where; then what goes into the sockets it is about."""
    out, there = [], lambda e: e["said"] + (f" ({e['at']})" if e["at"] else "")
    held = [x for x in p["lines"] if x.get("held")]
    for where in dict.fromkeys(x["held"] for x in held):
        these = [x for x in held if x["held"] == where]
        out += [""] * bool(out) + [f"{where if len(held) == len(p['lines']) else 'Held here with the rest'}, {len(these)} cable{'s' * (len(these) > 1)}:", "", *(f"{f'{k}.' if where in p['step'].get('groove', {}) else '-'} **{x['title']}**{', with it ' + ' and '.join(x['names'][1:]) if x['title'] == x['names'][0] and x['names'][1:] else ''}, {harness.harness()[x['names'][0]]['signal']}, {harness.harness()[x['names'][0]]['drawn']}" for k, x in enumerate(these, 1))]
    rows = {}                                                               # the CAN lines that lie side by side from plug to plug: one line
    for x in p["lines"]:
        if x["laid"] and not x.get("held"):
            rows.setdefault((tuple(there(e) for e in x["ends"]), re.sub("^CAN [A-C]", "CAN", x["title"])), []).append(x)
    for its in rows.values():
        x = its[0]
        c, coiled = harness.harness()[x["names"][0]], x["names"][0] in p["step"].get("coiled", [])
        through = next((heading((e["state"], 1)) for e in x["ends"][1:] if e["state"].startswith("through")), "")
        out.append(f"- **{one_name([x['title'] for x in its])}**, {c['signal']}, {'drawn ' + c['drawn'] if x['strands'] else 'still coiled, not drawn' if coiled else 'drawn in outline' if any('wires' in n for n in p['step'].get('shows', {})) else 'not drawn'}: from {there(x['ends'][0])} to {there(x['ends'][1])}{', ' + through if through else ''}.")
        for n, _ in also(x):
            c, (a, b) = harness.harness()[n], (harness.words((n,), side)[0] for side in (0, 1))
            out.append(f"- **{n}**, {c['signal']}, {'drawn ' + c['drawn'] if x['strands'] else 'still coiled, not drawn' if coiled else 'not drawn'}: from {a} to {b}, in one plug with **{x['title']}**.")
    if "row" in p["step"]:
        out += ["", "Side by side there, from the lowest up; where two are named, the first lies on the plastic and the second on it:", "",
                *(f"{k}. " + ", ".join(f"**{n}**" + (f", the {colour} wire" if colour else "") for n, colour in at) for k, at in enumerate(harness.row(p["step"]["row"]), 1))]
    into = {}                                                               # what goes into one plug or under one lug is one line, as it has one label
    for x in p["lines"]:
        for side, e in enumerate(x["ends"]):
            if e["now"] and not x["laid"] and not x.get("held"):
                into.setdefault((e["thing"], e["at"] or e["thing"].startswith("earth lug") or side), []).append((x, e, x["ends"][1 - side]))
    if into:
        out += ["", "Plugged in now, laid before:", ""]
    for its in into.values():
        cans = [x["title"] for x, *_ in its if re.match("CAN [A-C],", x["title"])]
        names = [f"**{n}**" for n in dict.fromkeys(one_name(cans) if x["title"] in cans else x["title"] for x, *_ in its)] + [f"**{n}**" for x, *_ in its for n, _ in also(x)]
        far = list(dict.fromkeys(said for _, _, o in its for said in (o["said"], *(said for _, said, _ in o["apart"]))))
        alone = len(names) == 1 and len(its) == 1
        out.append(f"- {listed(names)} into {there(its[0][1])}; {'its other end is' if alone else 'their other ends are'} at {listed(far)}.")
    return out


def strand_name(p):
    return f"strand-{p['step']['strand']['through'].lower()}.png"


def strand_picture(p, to):
    """The wires that go through a joint together, flat on the bench at their true lengths: a row for each cable, the two holds and the joint's bore between them."""
    import manual_annotate as ma
    from PIL import Image, ImageDraw
    gap, its = harness.strand(p["step"]["strand"]["through"])
    here = [c for c in its if records()[c["step"] - 1]["page"] == p["page"]]  # the others come from an earlier page and only pass
    its.sort(key=lambda c: c["name"] in p["step"]["strand"].get("free", ()))  # what the second hold leaves out comes last, past the end of its bar
    ROW, MM, TOP, FAR, x0 = 92, 2.0, 170, 200.0, 1200                        # FAR, mm: a longer end is drawn cut off, with an arrow
    LEFT, x1, high = x0 - MM * FAR, x0 + MM * gap, TOP + ROW * len(its)
    img = Image.new("RGB", (3200 * 2, (high + 80) * 2), ma.BG)
    d, big, small, ink, pale = ImageDraw.Draw(img), ma.font(27 * 2), ma.font(23 * 2), (45, 48, 52), (110, 112, 118)
    put = lambda x, y, text, font=small, fill=ink, anchor="lm": d.text((2 * x, 2 * y), text, font=font, fill=fill, anchor=anchor)
    mid, lanes = (TOP + high) / 2 - ROW / 2, [w for c in its for w in c["wires"]]
    pitch = 9.0
    d.rectangle((2 * (x0 + 40), 2 * (mid - pitch * len(lanes) / 2 - 16), 2 * (x1 - 40), 2 * (mid + pitch * len(lanes) / 2 + 16)), fill=(226, 228, 232))
    put((x0 + x1) / 2, mid - pitch * len(lanes) / 2 - 36, f"{p['step']['strand']['through']}'s bore", fill=pale, anchor="mm")
    k, five = 0, lambda mm: f"{5 * round(mm / 5)}"
    def both(c, k):
        """How far the wires of a cable go on: one figure, or with two wires apart, one for each colour."""
        far, colours = [five(w[k]) for w in c["wires"]], harness.harness()[c["name"]]["colours"]
        colours = colours if len(colours) == len(far) else list(dict.fromkeys(colours))        # wires that fork at their ends have more pins than colours
        if len(set(colours)) == 1 and len(set(far)) > 1:
            return " and ".join(sorted(far, key=int)) + " mm"
        return f"{far[0]} mm" if len(set(far)) == 1 else ", ".join(f"{colour} {mm} mm" for colour, mm in zip(colours, far))
    for i, c in enumerate(its):
        cable, y = harness.harness()[c["name"]], TOP + ROW * i
        colour = harness.SHADE[cable["drawn"]]
        for j, (thick, before, after) in enumerate(c["wires"]):
            own, lane = y + 12 * (j - (len(c["wires"]) - 1) / 2), mid + pitch * (k - (len(lanes) - 1) / 2)
            a, b = max(x0 - MM * before, LEFT), x1 + MM * min(after, FAR)
            way = [(a, own), (max(a, x0 - 70), own), (x0 - 12, lane), (x1 + 12, lane), (min(b, x1 + 70), own), (b, own)]
            for wide, fill in ((3.2 * thick + 3, ink), (3.2 * thick, colour)):
                d.line([(2 * q[0], 2 * q[1]) for q in way], fill=fill, width=round(2 * wide), joint="curve")
            k += 1
        a, b = max(LEFT, x0 - MM * max(w[1] for w in c["wires"])), x1 + MM * min(FAR, max(w[2] for w in c["wires"]))
        if max(w[2] for w in c["wires"]) > FAR:
            d.polygon([(2 * (b + 26), 2 * y), (2 * b, 2 * (y - 9)), (2 * b, 2 * (y + 9))], fill=ink)
            b += 20
        if c in here and a == LEFT:
            d.polygon([(2 * (LEFT - 26), 2 * y), (2 * LEFT, 2 * (y - 9)), (2 * LEFT, 2 * (y + 9))], fill=ink)
        ends = [harness.words([c["name"]], side)[0] for side in (0, 1)]
        ends = ["the " + e if e.startswith("plug") else e for e in ends]
        if c in here:
            put(b + 22, y - 14, f"{c['name']}: cut to {cable['mm']} mm", big)
            put(b + 22, y + 17, f"{both(c, 2)} on to {ends[1]}", fill=pale)
            said = f"{both(c, 1)} from {ends[0]}"
            room, long = x0 - 78 - a, d.textlength(said, font=small) / 2     # over its line, or before it if that is short
            over_ = y - 16 - 6 * len(c["wires"])                            # two wires stand higher than one
            put(*((a, over_) if room > long else (x0 - 78, over_) if room > .6 * long else (a - (40 if a == LEFT else 14), y)), said, fill=pale, anchor="lm" if room > long else "rm")
        else:
            d.polygon([(2 * (LEFT - 26), 2 * y), (2 * LEFT, 2 * (y - 9)), (2 * LEFT, 2 * (y + 9))], fill=ink)
            put(b + 22, y - 14, c["name"], big, pale)
            put(b + 22, y + 17, f"{both(c, 2)} on to {ends[1]}", fill=pale)
            put(x0 - 78, y - 22, f"from {ends[0]}, since step {c['step']}", fill=pale, anchor="rm")
    free = sum(len(c["wires"]) for c in its if c["name"] in p["step"]["strand"].get("free", ()))
    for x, said, side, out in ((x0, p["step"]["strand"]["said"][0], "rm", 0), (x1, p["step"]["strand"]["said"][1], "lm", free)):
        d.rounded_rectangle((2 * (x - 6), 2 * (mid - pitch * len(lanes) / 2 - 8), 2 * (x + 6), 2 * (mid + pitch * (len(lanes) / 2 - out) + (0 if out else 8))), 8, fill=ink)
        d.line((2 * x, 2 * 88, 2 * x, 2 * (mid - pitch * len(lanes) / 2 - 8)), fill=pale, width=3)
        put(x + (12 if side == "lm" else -12), 88, said, big, anchor=side)
    d.line((2 * x0, 2 * 100, 2 * x1, 2 * 100), fill=pale, width=3)
    put((x0 + x1) / 2, 118, f"{five(gap)} mm", fill=pale, anchor="mm")
    x = np.flatnonzero((np.asarray(img) != ma.BG).any(axis=(0, 2)))         # as wide as what is drawn
    img = img.crop((x[0] - 80, 0, x[-1] + 80, img.height))
    img.resize((img.width // 2, img.height // 2), Image.LANCZOS).save(to)


def plug_picture(to):
    """How the pins of a thin wire's plug are counted, drawn once: the plug as the builder holds it, wires towards the eye, latch up."""
    import manual_annotate as ma
    from PIL import Image, ImageDraw
    img = Image.new("RGB", (1920, 420), ma.BG)
    d, big, small, ink, pale = ImageDraw.Draw(img), ma.font(38), ma.font(30), (45, 48, 52), (156, 149, 158)
    d.rounded_rectangle((560, 130, 1360, 290), 8, outline=ink, width=5)
    d.rounded_rectangle((760, 90, 1160, 130), 6, outline=ink, width=5)
    d.text((960, 60), "latch", font=small, fill=pale, anchor="mm")
    for k in range(4):
        x = 675 + 190 * k
        d.rectangle((x - 50, 160, x + 50, 260), outline=ink, width=4)
        d.ellipse((x - 30, 180, x + 30, 240), fill=(196, 199, 204), outline=ink, width=3)
        d.text((x, 335), str(k + 1), font=big, fill=ink, anchor="mm")
    d.text((960, 390), "wires towards you, latch up: pin 1 is on the left, whatever the number of pins", font=small, fill=ink, anchor="mm")
    img.save(to)


# what stands at a cable's end: how that end is made. {n}: its pins, {at}: what it sits on
ENDS = {"GH 1.25": "a contact on each wire, then into a {n}-pin GH housing, until each one clicks", "XT30": "the power plug, soldered on, a shrink sleeve over each wire's cup", "XT30, sockets on the board": "the other half of the power plug, the one with bare pins, soldered on, a shrink sleeve over each wire's cup. No other place takes this half",
        "lug in metal": "an M3 ring lug, crimped on, its plastic sleeve over the crimp", "terminal": "bare. The ferrules come on inside the box, behind its gland", "soldered": "bare, stripped and tinned: it is soldered on there",
        "Micro-Fit 3.0, wire to wire": "a {half} contact on each wire, then into the half of the latching 2 x 2 plug that takes {half} contacts",
        "Micro-Fit 3.0, wire to wire, 6 pins": "a {half} contact on each wire, of the size for {wire}, then into the half of the latching 2 x 3 plug that takes {half} contacts",
        "Micro-Fit 3.0, wire to wire, 2 pins": "a {half} contact on each wire, then into the half of the small latching 2-pin plug that takes {half} contacts", "ZH 1.5": "a contact on each wire, then into a {n}-pin ZH housing, the camera's own size",
        "pin strip, two rows": "a contact on each wire, then into the housing of 2 x 20",
        "XT60": "bare. The larger power plug, XT60, is soldered on inside the box, behind its gland, a shrink sleeve over each of its two joints, its cover over both", "crimped": "as it comes, nothing to fit", **dict.fromkeys(("USB A", "USB C", "XT30(2+2)", "round 5.5 x 2.5", "round, not 5.5", "SH 1.0"), "its own plug stays on"), "bare pins": "a 2.54 mm contact on each wire, as in the Jetson's housing, a shrink sleeve over each"}
LATE = {"GH 1.25", "Micro-Fit 3.0, wire to wire", "Micro-Fit 3.0, wire to wire, 6 pins", "ZH 1.5"}            # contacts pass a joint's bore, their housing does not
READY = 150, 200, 300                                                                 # mm: PLG-SH-CABLE in BOM.csv
SKUS = {("Micro-Fit 3.0, wire to wire", 4): "PLG-CAMERA", ("Micro-Fit 3.0, wire to wire, 2 pins", 2): "PLG-FAN", ("ZH 1.5", 4): "PLG-ZH-4", ("Micro-Fit 3.0, wire to wire, 6 pins", 6): "PLG-WRIST",
        ("pin strip, two rows", 40): "PLG-JETSON", ("XT30", 2): "PLG-XT30-F", ("XT30, sockets on the board", 2): "PLG-XT30-M"}


@lru_cache
def ends():
    """Each wire's two ends as the data has them: {cable: [[(kind, pins, what a person reads there, what it carries, its place)], [...]]}."""
    import cables
    text = harness.data("cables")
    there = cables.places(text, cables.sorts(text, lambda *_: None))
    out = {}
    for name, c in harness.harness().items():
        out[name] = [[], []]
        for side, thing in enumerate(c["ends"]):
            for w in c["wires"]:
                place, number, what = cables.pin(there, thing, w[side])
                _, kind, pins = there[thing][place]
                plug, at = cables.reads(text, there, thing, w[side])
                at = ("-" if what == "zero" else "+") if kind.startswith("XT") and at in ("pin 1", "pin 2") else at      # by what the wire carries: which pin is plus differs from plug to plug
                out[name][side].append((kind, len(pins), at, "CAN reference" if c["signal"] == "CAN reference" else what, (thing, place, number)))
    return out


@lru_cache
def sleeves():
    """The thin Teflon sleeves a cable wears: {cable: [(joint, mm)]}."""
    import bought
    import wiring
    text, items, out = harness.data("wiring"), bought.shapes(("boards", "wired camera")), {}
    for w in wiring.lines(text, fitted=("boards", "wired camera")):
        if w.get("kind") == "sleeve":
            whose = {"sleeve over the safety line": "safety line", "wrist USB": "wrist camera's USB"}
            of = next(v for k, v in whose.items() if w["name"].startswith(k))
            for joint, (_, _, mm) in zip(w["through"], wiring.pieces(w, text, items)):
                for n in harness.harness():
                    if n.startswith(of) and joint in passes(n):
                        out.setdefault(n, []).append((joint, math.floor(mm) - 1))
    return out


def bought(name):
    """Whether a cable comes with the thing it belongs to, or ready-made, with nothing left to do at its ends. A plug between two wires is always put on here."""
    c = harness.harness()[name]
    return "line" not in c and "AWG" not in c.get("is", "") and not re.search("cut to|cut off|crimped into", c.get("is", "")) and not {e[0] for side in ends()[name] for e in side} & {"crimped", "Micro-Fit 3.0, wire to wire", "Micro-Fit 3.0, wire to wire, 2 pins", "Micro-Fit 3.0, wire to wire, 6 pins"}


def passes(name):
    """The joints through whose bore a cable goes."""
    links = [harness.LINKS.index(on) for way in harness.route(name) for _, on, _ in way]
    return harness.LINKS[min(links) + 1:max(links) + 1] if links else ()


def ready_made(name):
    """The length of the cable with a small plug at both ends that is bought for this one, mm; None for any other."""
    said = harness.harness()[name].get("is", "")
    if "ready-made" not in said or "JST SH" not in said:
        return None
    return READY[-1] if "cut off" in said else next(mm for mm in READY if mm >= harness.cut(name))        # one that loses a plug is cut from the longest, as BOM.csv counts them


def one_plug(name):
    """Whether one of that cable's two plugs is cut off, for other contacts."""
    return ready_made(name) is not None and "cut off" in harness.harness()[name]["is"]


def sensor_wires(name):
    """What the wires of the two sensors on one plug are cut to, mm: the first one's and the second's. The nearer one has 100 at most, so that its plug reaches no other board."""
    long = [sum(np.linalg.norm(np.diff(np.concatenate([line for _, line in parts]), axis=0), axis=1)) for _, parts in harness.laid()[name]]
    return [min(100, harness.cut(name)) if mm == min(long) else harness.cut(name) for mm in long]


def cut_to(name):
    """What stands in a page's list of cables as the length to cut."""
    c = harness.harness()[name]
    if c["mm"]:
        return f"{c['mm']} mm"
    if m := re.search(r"(?:cut to |AWG, )([\d.]+ m)\b", c.get("is", "")):
        return m[1]
    if name.startswith("sensors"):
        return " and ".join(f"{mm} mm" for mm in sensor_wires(name)) + ", their own wires"
    if mm := ready_made(name):
        return f"ready-made, {mm / 10:g} cm" + (f", one plug cut off, {harness.cut(name)} mm left" if one_plug(name) else "")
    if any("Cut " in t for t in order._order()["made"].get(name, [])):
        return "as its entry says"
    if bought(name):
        return "bought as it is"
    own = re.search(r"\bown\b", c.get("is", ""))
    return f"{harness.cut(name)} mm" + (", its own wires" if own else "") if harness.cut(name) else "bought as it is" if own else "as its entry says" if name in order._order()["made"] else "measured in place"


def made():
    """The cables in the order in which they are laid, each with those it shares a plug with at both ends: [(names, step, its ends in words, for each side whether its housing waits until it is through a bore)]."""
    out, laid = [], harness.history()[0]
    for p in records():
        for x in p["lines"]:
            if x["laid"] and not x.get("held"):
                out.append((x["names"], p["number"], [e["said"] for e in x["ends"]], {1} if passes(x["names"][0]) else set()))
    for n in harness.harness():
        if n not in laid and (at := next((k for start, k in {"bench lead": 2, "service lead": 3, "bench supply's lead": 6}.items() if n.startswith(start)), 0)):
            out.insert(0, ((n,), at, [harness.words([n], side)[0] for side in (0, 1)], set()))
    return out


def recipe(names, number, said, late):
    """How one cable is made: a table of its wires, pin by pin, and the steps."""
    all_, lines = harness.harness(), {w["name"]: w for w in harness.data("wiring")["line"]}
    c, line = all_[names[0]], lines.get(all_[names[0]].get("line"), {})
    rows = [(all_[n]["colours"][i] or "", a[3], a, b, n) for n in names for i, (a, b) in enumerate(zip(*ends()[n]))]
    kinds = [{r[2 + side][0] for r in rows} for side in (0, 1)]
    there = lambda n, side: said[side] if all_[n]["ends"][side] == c["ends"][side] else harness.words([n], side)[0]        # two cables may share a plug at one end and part before the other
    at_ = lambda r, side: r[2 + side][2] if there(r[4], side) == said[side] else f"{there(r[4], side)}, {r[2 + side][2]}"
    out = [f"### {harness.title(names)}", "", f"Used in step {number}. " + (f"{line['kind']}, {c['mm']} mm." if c["mm"] else f"{c['is'][0].upper()}{c['is'][1:]}." if "is" in c else ""), ""]
    extra = [q.replace("{mm}", str(harness.cut(names[0]))) for q in order._order()["made"].get(names[0], [])]
    if (mm := ready_made(names[0])) and not one_plug(names[0]):
        return out + [f"1. The one of {mm / 10:g} cm. What is too long is folded in at a tie.", "2. The meter, before it goes in: pin 1 to pin 1, and so on to 4. They are sold crossed over too, and the colours of their wires tell nothing.", ""]
    if bought(names[0]):
        return out + ([*(f"{i}. {t}." for i, t in enumerate(extra, 1)), ""] if extra else ["Nothing to make: it is bought as it is.", ""])
    out += table([*(["Wire"] if any(r[0] for r in rows) else []), "Carries", *(f"At {t}" + (f", {at}" if (at := harness.words(names, side)[1]).startswith("its") else "") for side, t in enumerate(said))], [(*([r[0]] if any(q[0] for q in rows) else []), r[1], at_(r, 0), at_(r, 1)) for r in rows])
    steps, many = [], lambda colours: " and ".join(filter(None, [", ".join(f"a{'n' * (q[0] == 'o')} {q}" for q in colours[:-1]), f"a{'n' * (colours[-1][0] == 'o')} {colours[-1]}"]))
    steps += [t for t in extra if not t.startswith("The meter:")]
    for n in names:
        k, own = all_[n], lines.get(all_[n].get("line"), {})
        colours = list(dict.fromkeys(q for q in k["colours"] if q))
        if own.get("turns"):
            steps += [f"Cut {many(colours)} wire, {math.ceil(k['mm'] * 1.05 / 10) * 10} mm each: 5 % longer than they will be, as twisting takes some",
                      f"[Twist the two together](rules.md#twisting-a-pair), {own['turns']} turns in every 100 mm, then cut the pair to {k['mm']} mm"]
        elif k["mm"]:
            steps.append(f"Cut {many(colours)} wire, {k['mm']} mm{' each' if len(colours) > 1 else ''}" + (f". {'They are' if len(colours) > 1 else 'It is'} not twisted in with the others" if n != names[0] else "") + (", one of each, though the table has two: each forks into two contacts at one of its ends, as said below" if k.get("forks") and len(k["wires"]) == 2 * len(colours) else ""))
        elif re.search(r"\d (m|mm)\b", k.get("is", "")) or any(t.startswith("Cut ") for t in extra):
            pass
        elif one_plug(n):
            steps.append(f"The ready-made one of {ready_made(n) / 10:g} cm, one of its plugs cut off, so that {harness.cut(n)} mm are left. Which wire is on which pin of the plug that stays, the meter says and not the colour: many have black on pin 1, which is 5 V here")
        elif n.startswith("sensors"):
            one, two = sensor_wires(n)
            steps.append(f"The two sensors come with wires of their own, 0.3 m. Cut the first one's two wires to {one} mm and the second's to {two} mm, and mark the first with a strip of tape" + (". The one with 100 mm gets no longer ones: so its plug reaches no other board's socket" if 100 in (one, two) else ""))
        elif long := harness.cut(n):
            what = f"the {len(k['wires'])} wires to {next(there(n, side) for side in (0, 1) if there(n, side) != said[side])}" if any(there(n, side) != said[side] for side in (0, 1)) else f"its {len(k['wires'])} wires" if len(k["wires"]) > len(colours) else f"{many(colours)} wire"
            steps.append(f"Cut {what}, {long} mm{' each' if len(k['wires']) > 1 else ''}")
        elif {q[0] for q in ends()[n][0]} != {"crimped"}:
            steps.append("Cut its wires once both the things it joins are in their place: laid along their way, and 20 mm more")
    if worn := [w for n in names[:1] for w in sleeves().get(n, [])]:
        steps.append(f"Slide its [Teflon sleeve{'s' if len(worn) > 1 else ''}](rules.md#sleeves-in-a-bore) over all four wires before the second end gets its contacts: " + ", ".join(f"{mm} mm for {j}'s bore" for j, mm in worn))
    for side in (0, 1):
        for kind in sorted(kinds[side]):
            whose, first = next((r[4], r[2 + side]) for r in rows if r[2 + side][0] == kind)
            how = "bare for 10 mm, under its post" if said[side] == "the bench supply" else ENDS["crimped"] if kind == "soldered" and ("own wires" in all_[whose].get("is", "") or side and "own cable" in all_[whose].get("is", "")) else ENDS[kind].format(n=first[1], at=said[side], half="socket" if first[4][1] == "in" else "pin", wire="20 AWG" if "20 AWG" in line.get("kind", "") else "thin wire")      # the side that brings the 5 V has the sockets: nothing bare is live
            if side in late and kind in LATE:
                how = how.replace(", then into", ". Not yet into", 1) + f": that comes once the wires are through {' and '.join(passes(names[0])) if len(passes(names[0])) < 3 else passes(names[0])[0] + ' to ' + passes(names[0])[-1]}" + (f", and its camera stands there, in step {harness.history()[0][names[0]][1][side] + 1}" if kind == "ZH 1.5" and harness.history()[0][names[0]][1][side] else "")
            if side in late and kind.startswith("XT30"):
                how = "not yet its power plug, which does not pass a bore: it is [soldered on](ends-made-at-the-arm.md#a-48-v-plug-soldered-on) once the wires are through"
            elif side in late and kind == "lug in metal":
                how = "bare for now: its M3 ring lug is crimped on once the wire is through"
            steps.append(f"At {there(whose, side)}: {how}".replace("into a 8-", "into an 8-").replace("into a 11-", "into an 11-"))
        shared = sorted({harness.title([m]) for m, (a, b) in ends().items() if m not in names and (m in harness.history()[0] or m.startswith("bench lead")) and m.startswith("bench") == names[0].startswith("bench") for q in (a, b) for e in q
                         if e[0] in LATE and e[4][:2] in {r[2 + side][4][:2] for r in rows}})
        if shared:
            steps.append(f"The housing at {said[side]} also takes {' and '.join(shared)}: make them together")
    none, never = harness.spare()
    for n in names:
        if n in none:
            steps.append(f"{'No' if n == names[0] else n + ': no'} [length to spare](rules.md#30-mm-to-spare) at {' and '.join(said[c['ends'].index(q)] if q in c['ends'] else q for q in none[n])}: there is no room for it")
        if n in never:
            steps.append(f"Never any [length to spare](rules.md#30-mm-to-spare) at {never[n][0]}: {never[n][1][0].lower()}{never[n][1][1:]}")
    if c.get("forks"):
        steps.append(f"Mind: {c['forks']}")
    import bom
    import cables
    sort = cables.sorts(harness.data("cables"), lambda *_: None)["t-board J12"][2]     # the sensors' plug says at which joint the board is
    for side, thing in enumerate(c["ends"]):
        if thing.startswith("T board at ") and names[0].startswith("sensor") and any(r[2 + side][4][1] == "J12" for r in rows):
            ohm = dict(re.findall(r"(J\d)=(\d+)", re.sub(r"(\d+) at (J\d)", r"\2=\1", next(r["where it goes"] for r in bom.lines() if r["sku"] == "RES-WHICH"))))[thing[-2:]]
            asks = next(k for k, what in enumerate(sort, 1) if what == "which joint")
            free = asks, next(k for k, what in enumerate(sort, 1) if k > asks and what == "zero")        # the zeros before it have a sensor's wire each
            steps.append(f"In that housing a resistor of {ohm} kΩ as well, a contact on each leg, between pins {free[0]} and {free[1]}: by it the board knows that it is the one at {thing[-2:]}")
    steps.append(next((t for t in extra if t.startswith("The meter:")), "") or "[Measure it](rules.md#measuring-a-cable), " + ("wire by wire, as the table says, and each wire against its neighbours, which has to stay open" if len(rows) > 1 else "from end to end"))
    steps.append(f"Mark both ends with its name on a small flag of cloth tape: {harness.title(names)}")
    return out + [*(f"{i}. {t}." for i, t in enumerate(steps, 1)), ""]


def cable_chapter():
    """How each cable is made, one after the other, in the order in which the steps lay them."""
    import bom
    list_, all_, all_made = {r["sku"]: r for r in bom.lines()}, order._order(), made()
    out = ["# Cables", "", "[All pages](README.md) · [Rules](rules.md)", "", "All cables are made and measured before the arm is begun, except where an end has to wait: that is said at the cable. In the tables stands what is printed beside each place; "
           "at a power plug + and - are moulded into it.", "", LONG.replace("lies here", "lies on the drawn arm"), "", "![How the pins of a plug are counted](plug-pins.png)", "",
           "**Plugs with two rows.** The latching 2 x 2 plugs of the cameras: 1 and 2 are one row, 3 and 4 the other. The second half is made while it is plugged into the first, each wire opposite the one with the same number, and a dot of paint on both marks where 1 is. "
           "The housing of 2 x 20 for the Jetson counts across its two rows, 1 and 2 side by side, then 3 and 4: so 1 is the first of one row, 6, 8 and 10 the third, fourth and fifth of the other. A dot of paint marks 1 here too. "
           "The latching 2 x 3 plug behind J6 counts like the cameras': 1 to 3 are one row, 4 to 6 the other.", "",
           "**A USB A plug** has its contacts 1 to 4 in a row: the two outer, longer ones are 5 V and zero, the two inner ones data. Which end is 1, the meter says: the plug in a USB charger, the bare wires at the other end kept apart, plus is 1.", ""]
    housings, uses = set(), Counter()
    pins = set()
    for n in (n for names, *_ in all_made for n in names if not bought(n)):
        for kind, many, _, _, place in (e for side in ends()[n] for e in side):
            housings.add((kind, many, *place[:2]))
            if kind == "GH 1.25":
                pins.add(place)
            uses["PLG-LUG-TRUNK"] += kind == "lug in metal"                 # one on each wire's end: two of them lie under one screw
    uses["PLG-SH-CABLE"] = sum(ready_made(n) is not None for names, *_ in all_made for n in names)
    for kind, many, thing, place in housings:
        if kind == "GH 1.25":
            uses[f"PLG-GH-{many}"] += 1
        elif (kind, many) in SKUS:
            uses[SKUS[kind, many]] += .5 if kind.startswith("Micro") else 1
    says = sum(thing.startswith("T board at ") and place == "J12" for _, _, thing, place in housings)      # each with a resistor on two contacts
    uses.update({"PLG-GH-PIN": len(pins) + 2 * says, "RES-WHICH": says})
    worn = [mm for n in (n for names, *_ in all_made for n in names) for _, mm in sleeves().get(n, [])]
    uses["WIR-SLEEVE"] = math.ceil(sum(worn) / 100) / 10
    out += ["## Hardware", "", "The plugs and sleeves of these cables. The empty ones that only cover a socket are on the pages where they go in.", "",
            *table(["Name", "Quantity"], [(list_[k]["what it is"], f"{n:g}" + (f" m, {len(worn)} pieces" if k == "WIR-SLEEVE" else "")) for k, n in sorted(uses.items())])]
    tools = [t for r in ("Crimping a GH contact", "Twisting a pair", "Power plugs", "An earth lug", "Measuring a cable") for t in all_["rule_tools"].get(r, [])] + ["BLD-CRIMP-SMALL", "BLD-CALLIPER", "BLD-TAPE", "BLD-MARKER"]
    out += ["## Tools", "", *(f"- {list_[k]['what it is']}" for k in dict.fromkeys(tools)), "", rule(["Crimping a GH contact", "Twisting a pair", "Sleeves in a bore", "Measuring a cable"]), ""]
    page_ = None
    for names, number, said, late in all_made:
        if records()[number - 1]["page"] != page_:
            page_ = records()[number - 1]["page"]
            out += [f"## {page_}", ""]
        out += recipe(names, number, said, late)
    bent = [n for names, *_ in all_made for n in names if {"J4", "J5", "J6"} & set(passes(n))]
    out += ["## The wrist's wires, a second time", "", "These go through J4, J5 or J6. They bend there with every move and are the first to break, if only after years. Once the wrist has run on the arm and none of them has pulled, each is made once more, to the length "
            "that the first one really needed: as far as that was finished before it went in, with its sleeves on and its ends marked. All in one bag, for [the repair](mending-the-wrist.md).", "",
            *table(["Cable", "Length to cut, by the drawing"], [(n, f"{harness.cut(n)} mm") for n in bent])]
    out += ["## Plugs without a cable", ""]
    for name, how in all_["plugs"].items():
        out += [f"### {name}", "", *(f"{i}. {t}." for i, t in enumerate(how, 1)), ""]
    return out


def keep(new, to):
    """The new picture in its place with 256 colours, a third of the weight; but only if one sees a difference: no view is drawn twice to the last shade, and git would keep both."""
    from PIL import Image
    light = noted.light(new.read_bytes())
    if not to.is_file() or Image.open(to).mode != "P" or not noted.looks_as(to.read_bytes(), light):
        to.write_bytes(light)


def table(head, rows):
    return ["| " + " | ".join(head) + " |", "|" + " --- |" * len(head), *("| " + " | ".join(str(c) for c in r) + " |" for r in rows), ""]


def draw_pictures(first=""):
    """Every picture into docs/manual, with its labels. A picture is drawn again when a shape, its view or the way of drawing has changed, its labels when their text, the cables' ways or this file's way of drawing has."""
    import manual_annotate
    import manual_draw
    OUT.mkdir(parents=True, exist_ok=True)
    DOCS.mkdir(parents=True, exist_ok=True)
    how = hashlib.md5(b"".join(open(m.__file__, "rb").read() for m in (manual_annotate, manual_draw)) + "".join(inspect.getsource(f) for f in (over, empties, plug_at, short, together, also, soldered, plug_rows, parted, off_the_others, clear_place, free_place, labels, heading, on_it, in_view, _aim)).encode()).hexdigest()
    drawn_how = open(manual_draw.__file__, encoding="utf-8").read()
    ready, camera_of = OUT / "ready.png", lambda p: json.loads((OUT / (p["name"] + ".png.json")).read_text(encoding="utf-8"))
    if lost := [f"step {p['number']}: {w}" for p in pictures() for w in loose(p)]:
        raise SystemExit("a coloured wire ends on nothing one can see:\n" + "\n".join(lost))
    if lost := [f"step {p['number']}: {w}" for p in pictures() for w in told_apart(p)] + unnamed_screws() + unshown_plugs():
        raise SystemExit("a picture would tell it wrongly:\n" + "\n".join(lost))
    wrong = []
    known = {t.split()[0]: f.with_suffix("") for f in OUT.glob("*.txt") if (t := f.read_text(encoding="utf-8"))}       # by what it shows: a step more or less changes the numbers in the names only
    for p in sorted(pictures(), key=lambda p: not first or first.lower() not in p["page"].lower()):       # each finished before the next
        cam, plain, done, same = camera(p), OUT / (p["name"] + ".png"), OUT / (p["name"] + "-labelled.png"), OUT / (p["name"] + ".txt")
        wires = [(x["title"], x["colour"], x["laid"], [steady(q, .1) for q in x["strands"]], [(e["said"], e["at"], e["state"], e["now"]) for e in x["ends"]]) for x in p["lines"]]
        tells = [hashlib.md5((drawn_how + seen(p["name"])).encode()).hexdigest(), hashlib.md5((how + repr((wires, [(n, order.tight(n)) for n in p["screws"]], p["step"].get("turned"), p["label"], p["step"].get("groove"), p["number"]))).encode()).hexdigest()]
        was = same.read_text(encoding="utf-8").split() if same.is_file() else []
        if (not plain.is_file() or was[:1] != tells[:1]) and tells[0] in known:
            for end in (".png", ".png.json", ".png.wires.png"):
                if (it := Path(f"{known[tells[0]]}{end}")).is_file():
                    shutil.copyfile(it, OUT / (p["name"] + end))
            same.write_text(tells[0], encoding="utf-8")
            was = [tells[0]]
        if not plain.is_file() or was[:1] != tells[:1]:
            manual_draw.draw(p, cam, SIZE, plain)
            same.write_text(tells[0], encoding="utf-8")                      # its labels are still to come
            was = []
        if not done.is_file() or was != tells:
            try:
                view = dict(name=p["name"], camera=cam, labels=labels(p, plain))
                p["labels"] = view["labels"]
                (OUT / "labelled.json").write_text(json.dumps(dict(size=SIZE, views=[view]), indent=1), encoding="utf-8")
                manual_annotate.main(OUT / "labelled.json", p["name"], plain, done)
                if p["lines"] or p["label"]:
                    over(done, p, camera_of(p))
            except SystemExit as error:                                     # the others are drawn all the same
                wrong.append(str(error) if str(error) != "1" else f"{p['name']}: a label too near to the drawing")
                print(wrong[-1], flush=True)
                continue
            same.write_text("\n".join(tells), encoding="utf-8")
        keep(done, DOCS / (p["name"] + ".png"))
        print(p["name"], flush=True)
    colour_key(ready)
    keep(ready, DOCS / "wire-colours.png")
    plug_picture(ready)
    keep(ready, DOCS / "plug-pins.png")
    for p in records():
        if "strand" in p["step"]:
            strand_picture(p, ready)
            keep(ready, DOCS / strand_name(p))
    for b in order._order()["beside"]:
        if "side" in b:
            now, same = hashlib.md5((drawn_how + spare_mark(b["side"]) + inspect.getsource(spare_picture) + inspect.getsource(spare_view)).encode()).hexdigest(), OUT / "spare-threads.txt"
            for s in b["side"]:
                if not (DOCS / f"{spare_name(s)}.png").is_file() or not same.is_file() or same.read_text(encoding="utf-8") != now:
                    spare_picture(s, ready)
                    keep(ready, DOCS / f"{spare_name(s)}.png")
            same.write_text(now, encoding="utf-8")
    if wrong:
        raise SystemExit("pictures without their labels:\n" + "\n".join(wrong))


def texts():
    """Every page of the manual: {its file: what it says}. A page for each sub-assembly, the cables, the rules, and a front page."""
    titles = list(dict.fromkeys(p["page"] for p in records()))
    each = {t: [p for p in records() if p["page"] == t] for t in titles}
    file = lambda t: f"{anchor(t)}.md"                                      # no number in it: other pages of this repo link here, and steps come and go
    out = {file(t): chapter(t, each[t]) for t in titles} | {"cables.md": cable_chapter()}
    out["rules.md"] = ["# Rules", "", "[All pages](README.md)", "", "What holds at every step. Each step names those it needs most.", ""]
    for n, t in order._order()["always"].items():
        out["rules.md"] += [f"## {n}", "", f"{order.words(t)}.", ""]
    for b in order._order()["beside"]:
        at = lambda begins: next(p for p in records() if p["step"]["do"].startswith(begins))
        t = re.sub(r"\{picture: ([^{}]+)\}", lambda m: next(p["name"] for p in pictures() if p["number"] == at(m[1])["number"]) + ".png", b["text"])
        t = re.sub(r"\{step: [^{}]+\}", lambda m: (lambda said: f"[{said}]({file(at(m[0][7:-1])['page'])}#{said.replace(' ', '-')})")(order.words(m[0])), t)       # words() stops if it is no step's beginning, or two steps'
        out[file(b["page"])] = [f"# {b['page']}", "", "<!-- written by CAD/manual.py from arm/order.toml: change it there" + (f". Its pictures are of the model {spare_mark(b['side'])}" if "side" in b else "") + " -->", "",
                                "[All pages](README.md) · [Rules](rules.md) · [Cables](cables.md)", "", order.words(t).strip(), "", *(x for s in b.get("side", []) for x in spare_words(s))]
    whole = next(p for p in reversed(pictures()) if p["page"] == titles[1])
    out["README.md"] = ["# OpenMechArm assembly manual", "", f"<!-- written by CAD/manual.py from arm/order.toml: change it there. Its picture is of the model {mark([whole])} -->", "",
                        f"![The base with its joint]({whole['name']}.png)", "",
                        *(f"{q}\n" for q in FRONT),
                        *table(["Page", "Steps"], [(f"[{t}]({file(t)})" + (", not for the first arm" if all(p["step"].get("later") for p in each[t]) else ""), f"{each[t][0]['number']} to {each[t][-1]['number']}") for t in titles]),
                        "- [Cables](cables.md): how each is made and measured, before the arm is begun", "- [Rules](rules.md): what holds at every step", *(f"- [{b['page']}]({file(b['page'])}): {b['about']}" for b in order._order()["beside"]), "",
                        *(["## Not there yet", "", "These steps rest on something that does not exist yet. The rest of the manual does not wait for it.", "", *(f"- **[Step {n}]({file(t)}#step-{n}):** {what}." for n, t, what in still_open()), ""] if still_open() else [])]
    link = lambda t: re.sub(r"(?<![\[(/\w])((?:Hardware|docs|sim|arm)/[\w./-]+\.(?:md|toml))", r"[\1](../../\1)", t)       # what stands elsewhere in the repo is one click away
    return {name: link("\n".join(t).rstrip("\n") + "\n") for name, t in out.items()}


def page(first=""):
    """docs/manual, pictures and text. The text first: it takes a minute or two, the pictures up to half an hour, and a part without its line in BOM.csv stops it. `first`: words of the page whose pictures come first."""
    said = texts()
    for name, t in said.items():
        (DOCS / name).write_text(t, encoding="utf-8")
    draw_pictures(first)
    every = "\n".join(said.values())
    for old in [*DOCS.glob("*.png"), *DOCS.glob("*.md")]:
        if f"({old.name})" not in every and old.name != "README.md":
            old.unlink()
    print(f"docs/manual: {len(records())} steps on {len(said)} pages, {len(pictures())} pictures, {sum(f.stat().st_size for f in DOCS.iterdir()) / 1e6:.1f} MB")


def unlisted(said):
    """What BOM.csv has on the arm and the pages' lists have not, or too few of. Screws are counted by their bags, wire by its length."""
    import bom
    has, arm, reasons = Counter(), Counter(), order._order()["not_in_a_step"]
    first = {f"{anchor(p['page'])}.md" for p in records() if not p["step"].get("later")} | {"cables.md"}
    for page_ in (t for n, t in said.items() if n in first):
        for part in re.split(r"\n##+ ", page_):
            if part.startswith(("What to print", "Parts", "Hardware")):
                has.update({what: float(n) for what, n in re.findall(r"^\| (.+?) \| ([\d.]+)", part, re.M)})      # one page has a name once
    for r in bom.lines():
        if not r["sku"].startswith(("SCR", "WIR")) and not order.like(r["sku"], reasons):
            arm[r["what it is"]] += float(r["on the arm"])
    return [f"{what}: {n:g} on the arm in BOM.csv, {has[what]:g} in the manual's lists" for what, n in arm.items() if has[what] < n]


def stale(said):
    """What of docs/manual is not what the data and the drawn arm give now."""
    old = [n for n, t in said.items() if not (DOCS / n).is_file() or (DOCS / n).read_text(encoding="utf-8") != t]
    old += [n for n, t in said.items() if n not in old and not all((DOCS / k).is_file() for k in re.findall(r"\]\(([\w-]+\.png)\)", t))]
    old += [f.name for f in sorted(DOCS.glob("*.md")) if f.name not in said]
    name = lambda n: (said[n] if n in said else (DOCS / n).read_text(encoding="utf-8")).splitlines()[0].lstrip("# ") + ("" if n in said else ", which is no page any more")
    return [f"docs/manual is not that of the arm as it is now, on the page{'s' * (len(old) > 1)} {', '.join(f'"{name(n)}"' for n in old)}: python CAD/manual.py page"] if old else []


def sources():
    """The fingerprint of every file that the manual is made from, and of the manual itself."""
    of = [("arm", "*.toml"), ("arm", "*.py"), ("CAD", "**/*.py"), ("CAD", "**/*.toml"), ("CAD", "**/*.json"), ("CAD", "**/*.step"), ("Hardware/boards", "**/*.kicad_pcb"), ("Hardware/boards", "**/*.toml"), ("Hardware/boards", "**/*.step"),
          ("Hardware/cables", "*.json"), ("Hardware/cables", "*.py"), ("Hardware/vendor/models", "*"), ("tools", "**/*.*"), ("sim", "*.py"), ("sim/apps", "*.py"), ("sim/apps", "*.toml"), ("docs/manual", "*"), (".", "BOM.csv"), *((".", at.partition("#")[0]) for s in order.steps() for at in s.get("quotes", []))]
    out = hashlib.sha256()
    for f in sorted({f for folder, name in of for f in (solids.REPO / folder).glob(name) if f.is_file()}):
        out.update(f"{f.relative_to(solids.REPO).as_posix()} {hashlib.sha256(f.read_bytes()).hexdigest()}\n".encode())
    return out.hexdigest()


def behind():
    """What of docs/manual does not belong to the arm and the parts list as they are now, in words; nothing if all does. It takes two minutes; asked again with no file changed since, two seconds."""
    known, now = OUT / "behind.json", sources()
    if not known.is_file() or (last := json.loads(known.read_text(encoding="utf-8")))["of"] != now:
        said = texts()
        last = dict(of=now, said=stale(said) + unlisted(said))
        OUT.mkdir(parents=True, exist_ok=True)
        known.write_text(json.dumps(last), encoding="utf-8")
    return last["said"]


FRONT = ["In the pictures, blue is what a step adds, drawn apart along the way it goes in. What is there already is drawn in outline only. A step that fits a part and has wires too has two pictures: first the part as it goes on, then the wires, with the plugs on them in blue. A pale outline is a thing that comes later, or one that would hide a plug from you.",
         "**The joints** are J1 at the base, J2 the shoulder, J3 the elbow, and J4, J5 and J6 in the wrist. J1 is the first from the bench. What a joint turns belongs to the next: J1 turns the shoulder bracket, J2 the upper arm, J3 the forearm, "
         "J4 wrist bracket 1, J5 wrist bracket 2, J6 the tool flange.",
         "**Sides:** the arm looks to the front in its zero pose, stretched out forward. Left and right are the arm's own. The right is also called the open side, the left the upper arm's side. On the base plate the front edge is the one with two smooth 4 mm holes beside it.",
         "**The steps have one numbering** through all pages. Each step's screws lie ready in a bag with its number. Read a step to its end before you begin it, and first of all [the rules](rules.md).",
         "**Cables:** each kind of signal has its colour, in the pictures and, where it can be bought, on the wire."]
STRAND = ("What goes through one joint together is drawn here laid out flat, at one scale, each wire as thick as it is beside the others. Those with a length to cut are made for this page, the others came with an earlier one. Mark each with a strip of tape where its ties will sit: that shows later whether it lies as it should. What the bar of a hold does not cover goes by that hold. The distances are along the wire from its finished end, to the nearest 5 mm. "
          "What a length to cut has over the three together is for its two ends, half at each: to strip, and to try once more. No tie goes on here: a strand tied together cannot twist in the joint.")

LONG = "The length to cut is that of the cable as it lies here, 3 % and 5 mm more than its taut way, and more where a bend asks for it; with [30 mm to spare](rules.md#30-mm-to-spare) at nearly every plug and lug, and with its two ends, up to the next 10 mm."

LIE = ("In the pictures the wires lie as they do on the finished arm, each as thick as it is and, where it lies by itself, in its own colour; a twisted pair is one round wire in the colour of its signal. The small bows beside plugs and lugs are the [30 mm to spare](rules.md#30-mm-to-spare). A label with numbers has the wires in the order of the list above it, not in the order in which they lie in the picture. What hides a wire lets it show through, pale. Wires of earlier steps are drawn in outline only. A wire has its place in the picture also while it still waits for its board: the board or the plug that takes it later stands there already, as a pale outline, as does what would hide a plug from you, and the label at the wire's end names its socket and the step. Each label begins with the name printed beside the socket. "
       "A cable is named by where it goes. A joint has two sockets each for power, CAN and the safety line, and the two of a pair are joined inside: first and second only name their places in the picture. " + LONG)


def chapter(title, steps):
    """One page: what to print, the parts, the hardware and the tools of these steps, their cables, then step by step."""
    import bom
    list_, all_, kits = {r["sku"]: r for r in bom.lines()}, order._order(), bags()
    drawn, there = (tomllib.loads((solids.REPO / "arm" / f"{n}.toml").read_text(encoding="utf-8")) for n in ("arm", "bought"))
    files = {q["name"]: q["step"] for q in drawn["part"] + drawn["tool_part"]} | {n: f.relative_to(solids.CAD).with_suffix("").as_posix() for n, f in order.skin().items()}
    files |= {s["name"]: files[s["printed"]] for s in there["shape"] if s.get("printed") in files}      # arm/bought.toml says itself which drawn part a shape is
    fresh = [n for p in steps for n in dict.fromkeys([*(m for m in p["adds"] if m in things()), *(n for n in p["new"] if n not in solids.joints() and order.like(n, p["step"].get("shows", {})))])]
    named, uses, tools, hard = {}, Counter(), [], Counter()
    for n in dict.fromkeys(n for n in fresh if not n.startswith(("screws", "wires", *THERE))):
        key = files.get(n)
        found = [(len(w), sku) for sku, r in list_.items() for w in bom.drawn_as(r) if (w == f"{key}.step" if key else n.startswith(w))]
        if key and not found:                       # four alike share the first one's file
            found = [(1, sku) for sku, r in list_.items() if any(w.rsplit("-", 1)[0] == key.rsplit("-", 1)[0] for w in bom.drawn_as(r))]
        sku = solids.joints()[n]["spec"]["sku"] if n in solids.joints() else max(found)[1] if found else next((sku for begins, sku in NOT_BY_NAME.items() if re.match(begins, n)), None)
        if sku is None:
            raise SystemExit(f"{n}: no line of BOM.csv has it")
        named.setdefault(sku, []).append(n)
    parts = {sku: min(int(list_[sku]["on the arm"]) or int(list_[sku]["to buy"]), sum(not any(n.startswith(m + ",") for m in names) for n in names)) for sku, names in named.items()}      # "fixed camera, lens" is a piece of the "fixed camera"
    if all(p["step"].get("later") for p in steps):                          # BOM.csv counts none of these yet: two of a thing have a number each, "standoff 2"; what has names of its own is one thing in pieces
        parts |= {sku: max(Counter(re.sub(r" \d+$", "", n) for n in names).values()) for sku, names in named.items() if not parts[sku]}
    for p in steps:
        uses.update(p["step"].get("uses", {}))
        tools += p["step"].get("tools", []) + [t for r in p["step"].get("mind", []) for t in all_["rule_tools"].get(r, [])]
        for size, long, grade, n, _, how in kits.get(p["number"], []):
            hard[size, long, grade] += n
            tools += ["BLD-KEYS"] + (["BLD-GLUE"] if how.get("glue") else []) + ([] if "nm" not in how else ["BLD-TORQUE-DRIVER"] if how["nm"] <= 3 else ["BLD-TORQUE-WRENCH"])
    if missing := [k for k in [*uses, *tools] if k not in list_]:
        raise SystemExit(f"not in BOM.csv: {missing}")
    line = lambda sku: list_[sku]["what it is"]
    parts = {sku: n for sku, n in parts.items() if n}                       # the hotend's tool is not on the parts list any more
    printed = {k: n for k, n in parts.items() if k.startswith("PRT")}
    parts.pop("BRD-TIE", None)                      # few of them are drawn: the steps count them
    for sku in [k for k in parts if k.startswith("PLG")]:                   # a cable's own plugs come with it: the page on cables has them
        parts[sku] = sum(1 for n in named[sku] if re.fullmatch(r"J\d plug, cap|gripper, empty plug", n))
    parts = {sku: n for sku, n in parts.items() if n}
    uses.update({k: n for k, n in parts.items() if k.startswith("PLG")})
    made = {k: n for k, n in parts.items() if k not in printed and k not in uses}
    out = [f"# {title}", "", f"<!-- written by CAD/manual.py from arm/order.toml: change it there. Its pictures are of the model {mark(steps)} -->", "", "[All pages](README.md) · [Rules](rules.md) · [Cables](cables.md)", ""]
    if printed:
        out += ["## What to print", "", *table(["Part", "Quantity", "How"], [(line(k), printed[k], list_[k]["note"]) for k in printed])]
    alike = Counter()
    for k, n in made.items():
        alike[line(k), {"buy": "bought"}.get(list_[k]["how"], list_[k]["how"])] += n
    if made:
        out += ["## Parts", "", *table(["Part", "Quantity", "How"], [(what, n, how) for (what, how), n in alike.items()])]
    if hard or uses:
        out += ["## Hardware", "", *table(["Name", "Quantity"], [(f"{size} x {long} socket head cap screw" + (f", class {grade}" if grade != "any" else ""), n) for (size, long, grade), n in sorted(hard.items())] + [(line(k), f"{n:g} m" if list_[k]["unit"] == "m" else n) for k, n in uses.items()])]
        if any(p["lines"] for p in steps):
            out += ["The plugs, contacts, lugs and sleeves at the cables' ends are on the list of [the cables' page](cables.md#hardware).", ""]
    if tools:
        out += ["## Tools", "", *(f"- {line(k)}" for k in dict.fromkeys(tools)), ""]
    if laid := [n for p in steps for x in p["lines"] if x["laid"] for n in x["names"] if not x.get("held")]:
        own = [harness.harness()[n] | dict(said=[harness.words([n], side) for side in (0, 1)], at=anchor(harness.title(next(x["names"] for p in steps for x in p["lines"] if x["laid"] and n in x["names"])))) for n in laid]
        out += ["## Cables", "", *table(["Cable", "Signal", "From", "To", "Cut to"],
                [(f"[{k['name']}](cables.md#{k['at']})", k["signal"], *(said + (f" ({at})" if at else "") for said, at in k["said"]), cut_to(k["name"])) for k in own])]
    if any(p["lines"] for p in steps):
        out += [LIE, "", "![What the colours mean](wire-colours.png)", ""]
    if strands := [p for p in steps if "strand" in p["step"]]:
        out += [STRAND, ""]
        for p in strands:
            out += [f"![The strand through {p['step']['strand']['through']}, laid out flat]({strand_name(p)})", "", f"*The strand through {p['step']['strand']['through']}: all of it is in at step {p['number']}.*", ""]
    section, later = None, {}
    for p in records():
        for what in p["step"].get("bag", []):
            later.setdefault(what, []).append(p["number"])
    for p in steps:
        i, step = p["number"], p["step"]            # one numbering: that of arm/order.toml, which the bags have too
        if p["section"] != section:
            section = p["section"]
            out += [f"## {section}", ""] if section else []
        out += [f"### Step {i}", "", *([*told(p), ""] if p["lines"] else []), f"{order.words(step['do'])}.", ""]
        if step.get("note"):
            out += [f"{order.words(step['note'])}.", ""]
        if i in kits:
            out += [f"**Bag {i}**", ""]
            alike = {}
            for size, long, _, n, what, how in kits[i]:
                alike.setdefault((size, long), {}).setdefault(order.tight(how["of"]), []).append((n, how["of"] if how["of"] in later else what))
            for (size, long), hows in sorted(alike.items()):
                for how, rows in hows.items():
                    what = dict.fromkeys(what for _, what in rows if len(hows) > 1 or what in WHATS or what in later)
                    out += [f"- {sum(n for n, _ in rows)}x {size} x {long}" + "".join(f", {w}" for w in what) + "".join(f", for step {n}" for w in what for n in later.get(w, [])) + f": {how}."]
            out += [""]
        for what in step.get("bag", []):
            n, (size, long, _, many, _, how) = next((n, row) for n, rows in kits.items() for row in rows if what in (row[4], row[5]["of"]) and n < i)
            out += [f"**From bag {n}:** {many}x {size} x {long}: {order.tight(how['of'])}.", ""]
        if step.get("open"):
            out += [f"**Not there yet:** {order.words(step['open'])}.", ""]
        if step.get("mind"):
            out += [rule(step["mind"]), ""]
        for at in step.get("quotes", []):
            out += quoted(at)
        if "see" in step:
            for shot, what in zip(p["shots"], ("", ", the wires")):
                out += [f"![Step {i}{what}]({(p | shot)['name']}.png)", ""]
            out += [f"*Seen {side(step)}." + (" Some of what is there already is left out." if {"only", "without"} & {*step} else "") + "*", ""]
    return out


def quoted(at):
    """A section of another page of this repo as it stands there, for the step that needs it: "docs/electrics.md#its-heading". Its links and pictures go on working."""
    file, _, mark_ = at.partition("#")
    lines_ = (solids.REPO / file).read_text(encoding="utf-8").splitlines()
    heads = [(i, len(m[1]), anchor(m[2])) for i, t in enumerate(lines_) if (m := re.match(r"(#+) (.+)", t))]
    if mark_ not in [h for *_, h in heads]:
        raise SystemExit(f"arm/order.toml, quotes: {file} has no section {mark_}")
    first, deep = next((i, d) for i, d, h in heads if h == mark_)
    last = next((i for i, d, _ in heads if i > first and d <= deep), len(lines_))
    here = lambda m: m[0] if re.match(r"\w+:", m[1]) else f"](../../{file}{m[1]})" if m[1].startswith("#") else f"](../../{(solids.REPO / file).parent.joinpath(m[1].partition('#')[0]).resolve().relative_to(solids.REPO).as_posix()}{''.join(m[1].partition('#')[1:])})"
    text = re.sub(r"\]\(([^)\s]+)\)", here, "\n".join(lines_[first + 1:last]).strip())
    return [f"#### {lines_[first].lstrip('# ')}", "", *text.splitlines(), "", f"*This section stands in [{file}](../../{at}).*", ""]


def still_open():
    """What a step rests on and is not there yet: [(step, page, what)]. Each stands at its step and at the manual's start."""
    out = [(p["number"], p["page"], order.words(p["step"]["open"])) for p in records() if "open" in p["step"] and not p["step"].get("later")]
    out += [(n, p["page"], f"{how['of']}: how tight is not settled, {how['open']}") for p in records() for n in [p["number"]] for *_, how in bags().get(n, []) if "open" in how]
    return sorted(out)


WHATS = {what for _, _, _, what, _ in fasteners.OTHERS}


@lru_cache
def bags():
    """What is in each step's bag: {step: [(size, length, class, how many, what for, how it is tightened)]}."""
    out, known = {}, fit.names()
    for p in records():
        now = {*p["step"].get("screws", []), *p["adds"]}
        for size, long, _, grade, count, what, key in fasteners.listed():
            if key in now:
                of = what if what in WHATS else key
                t = order._order()["tight"].get(order.like(of, order._order()["tight"]))
                if t is None:
                    raise SystemExit(f"arm/order.toml says under [tight] nothing for: {of}")
                out.setdefault(p["number"], []).append((size, long, grade, count, what.replace("(first value)", "(its length is not settled yet)"), t | dict(of=of)))
        for size, long, count, what in p["step"].get("kit", []):
            out.setdefault(p["number"], []).append((size, long, "any", count, what, order._order()["tight"][order.like(what, order._order()["tight"])] | dict(of=what)))
    return out


def rule(names):
    return "Mind: " + ", ".join(f"[{n}](rules.md#{anchor(n)})" for n in names) + "." if names else ""


def side(step):
    """Where the eye is, in words. The arm looks along X, Y is its left."""
    see = step["see"]
    if see[2] > 3 * math.hypot(*see[:2]):
        return "from above, the front of the arm at the top"
    if see[2] < 0:
        return "from below" + (": the part lies turned over" if "turned" in step else "")
    ahead, left = see[0] / math.hypot(*see[:2]), see[1] / math.hypot(*see[:2])
    return "from the " + " and the ".join((["front" if ahead > 0 else "rear"] if abs(ahead) > .38 else []) + (["left" if left > 0 else "right"] if abs(left) > .38 else []))


def anchor(title):
    """GitHub's own link to a heading."""
    return re.sub(r"[^\w\- ]", "", title.lower()).replace(" ", "-")

# ---------------------------------------------------------------- the check

def legs(way):
    """A way as arm/order.toml has it, one straight line or several one after the other, the last bit of it first: a list of vectors."""
    return [np.array(leg, float) for leg in (way if way and isinstance(way[0], list) else [way])]


@lru_cache
def links():
    """The number of the joint whose output carries a thing, 0 for the bench. A joint's own body hangs on the one before."""
    import travel
    on = {p["name"]: p["on"] for p in tomllib.loads((solids.CAD / "skin" / "pieces.toml").read_text(encoding="utf-8"))["piece"]} | {s["name"]: s["on"] for f in (*OTHER, FITTED) for s, _ in solids.bought(f)}
    return {n: 0 if at == "bench" else int(at[1]) for n, at in on.items()} | travel.LINK | {n: i for i, n in enumerate(solids.joints())}


def turned_away(name, on, pose):
    """How another thing stands, seen from link `on`, with some joints turned (`pose` of a step); None if these do not move the two against each other."""
    lo, hi = sorted((on, links().get(name, 0)))
    return (on, tuple(sorted((int(j[1]), float(a)) for j, a in pose.items()))) if any(lo < int(j[1]) <= hi for j in pose) else None


@lru_cache(maxsize=None)
def solid(name, at=None):
    """A thing's solids for the check: our own boards and printed parts as they are drawn, the joints as plain cylinders, as their maker's model takes minutes for every
    part that lies against it. Nothing for a name that is only one of the boxes a printed part has in arm/bought.toml. A room that is kept free for plugs stands for them.
    `at`: as turned_away() has it."""
    if at:
        sys.path.insert(0, str(solids.CAD / "skin"))
        from try_skin import seen_from
        to = TopLoc_Location(solids.move(seen_from(at[0], links().get(name, 0), dict(at[1]))))
        return [s.Moved(to) for s in solid(name)]
    if name in solids.joints() or ", room for" in name or name in plugs():
        return fit.everything()[0][name]
    shape = things().get(name, [])
    return solids.pieces(solids.own_board(dict(board=shape))) if isinstance(shape, tuple) else shape


def boxed(shapes):
    """The boxes round some shapes: a row for each, its low and its high corner."""
    out = []
    for piece in shapes:
        b = fit._box(piece)
        lo, hi = (None, None) if b.IsVoid() else (b.CornerMin(), b.CornerMax())
        out.append([np.inf] * 3 + [-np.inf] * 3 if lo is None else [lo.X(), lo.Y(), lo.Z(), hi.X(), hi.Y(), hi.Z()])
    return np.array(out).reshape(-1, 6)


@lru_cache(maxsize=None)
def boxes(name, at=None):
    """The boxes round a thing's solids."""
    return boxed(solid(name, at))


@lru_cache(maxsize=None)
def surface(name, i, at=None):
    """Of one of a thing's solids: the boxes round its faces, a point on it, and the solid to ask about its inside."""
    piece = solid(name, at)[i]
    p = BRep_Tool.Pnt_s(TopoDS.Vertex(TopExp_Explorer(piece, TopAbs_VERTEX).Current()))
    return boxed(solids.faces(piece)), np.array([p.X(), p.Y(), p.Z()]), solids.Probe(piece)


def free_of(a, b, off):
    """Do two solids, (name, number, how it stands) each, the first moved by so much, surely share nothing? No face of one comes near a face of the other, and neither lies inside the other. Far quicker than
    to measure what they share, above all for a shell and what stands in it."""
    (mine, p, inside), (theirs, q, within) = surface(*a), surface(*b)
    near = (mine[:, None, :3] + off < theirs[None, :, 3:]).all(2) & (mine[:, None, 3:] + off > theirs[None, :, :3]).all(2)
    return not near.any() and not inside.metal(q - off) and not within.metal(p + off)


def way_in(name, way, others, pose):
    """What a thing meets on its last 300 mm, in words. `others`: names. `pose`: joints that stand turned meanwhile, in degrees; the way goes along with the thing."""
    pieces, mine, others = solid(name), boxes(name), [(n, turned_away(n, links().get(name, 0), pose)) for n in others]
    theirs, whose = np.concatenate([np.empty((0, 6)), *[boxes(*o) for o in others]]), [(n, s, (n, k, at)) for n, at in others for k, s in enumerate(solid(n, at))]

    def shared(off):
        """What it shares with what is there when it is so far off its place: (its piece, the other) -> mm³."""
        low, high = (mine[:, None, :3] + off < theirs[None, :, 3:]).all(2), (mine[:, None, 3:] + off > theirs[None, :, :3]).all(2)
        return {(i, k): solids.common(solids.moved(pieces[i], tuple(off)) if off.any() else pieces[i], whose[k][1]) for i, k in zip(*np.nonzero(low & high)) if not free_of((name, i), whose[k][2], off)}
    sits, off, gone = shared(np.zeros(3)), np.zeros(3), 0.0             # a plug is in its socket: what it shares with it there does not count, but may not grow
    for i, leg in enumerate(legs(way), 1):
        long = np.linalg.norm(leg)
        end = max(long, AWAY - gone) if i == len(legs(way)) else long
        for far in [*np.arange(1, min(end, 40), 1.5), *np.arange(40, end + 1, 5)]:
            if found := sorted({whose[k][0] for (p, k), v in shared(off + far * leg / long).items() if v > sits.get((p, k), 0) + .3}):
                return f"{name}: {gone + far:.0f} mm before its place it meets {', '.join(found)}"
        off, gone = off + leg, gone + long
    return None


def bends(name):
    return solids.bought_items.is_wire(name) or name.startswith("cable tie") or ", wires" in name or ", flat cable" in name


BY_HAND = 50.0                          # N that a hand holds against a screw, no more


def held_fast(only=()):
    """What keeps a part from turning along while its screws are tightened, by the word `held` that arm/order.toml has for each group with a torque: a hand, a tool or a part that is there. In words, what is wrong."""
    tight, bad, hands, count = order._order()["tight"], [], [], 0
    for p in records():
        for name in dict.fromkeys([*p["step"].get("screws", []), *p["screws"], *p["step"].get("bag", [])]):
            t = tight.get(order.like(name, tight), {})
            if "nm" not in t or only and p["number"] not in only:
                continue
            by, g, where = t.get("held"), screws().get(name), f"step {p['number']}, {name}: "
            count += 1
            if by is None:
                bad.append(where + f"{t['nm']:g} N·m, and arm/order.toml does not say what holds the part (`held`)")
            elif by == "hand":
                part = g and (g.get("holds") or g["part"])
                if "grip" not in t and part not in things():
                    bad.append(where + "held by hand, but how far from the screw? It is not drawn, so `grip` has to say it")
                    continue
                arm = t.get("grip") or np.ptp(corners(part) - np.outer(corners(part) @ g["into"], g["into"]), axis=0).max() / 2
                hands.append((t["nm"] / arm * 1000, name))
                if hands[-1][0] > BY_HAND:
                    bad.append(where + f"{t['nm']:g} N·m turn it out of a hand, which would have to hold {hands[-1][0]:.0f} N at {arm:.0f} mm")
            elif re.fullmatch(r"[A-Z]{3}-[A-Z0-9-]+", by):
                if by not in p["step"].get("tools", []):
                    bad.append(where + f"{by} holds the part, and is not among the step's tools")
            elif not any(order.like(n, {by: 0}) for n in (*p["old"], *p["new"])):
                bad.append(where + f"nothing called {by} is there yet to hold the part")
    print(f"Held while they are tightened: the parts of {count} groups of screws" + (f"; the most a hand holds is {max(hands)[0]:.0f} N, {max(hands)[1]}" if hands else ""))
    return bad


FOOT = "touch probe, foot"                # its shapes in arm/bought.toml are several; the milled part is what is drawn
THERE = "bench top", "wide hole through the bench top", "power box"                                           # stands there before the first step


def check(only=()):
    """Every part moved in along its way, past what is there then. A part without a way fails too, or a new one would be passed over. `only`: just these steps."""
    known, bad, done, open_ = (*fit.names(), *order.skin(), FOOT), [], 0, []
    units, drawn, came = {}, {*solids.parts(), FOOT}, set()
    moves = lambda n: solid(n) and not solids.bought_items.is_room(n) and not bends(n)
    fits = {s["name"] for f in (FITTED, *OTHER) for s, _ in solids.bought(f)} | drawn | set(solids.joints()) | set(order.skin())
    for number, step in enumerate(order.steps(), 1):
        unit, look = units.setdefault(step.get("apart", "arm"), []), not only or number in only
        way = step.get("shows", {}) | step.get("way", {})         # what a step only shows comes first, as the gripper's pinion does, before the body over it
        now, aside = [n for n in order._names(step, known) if n in fits], order._names(dict(adds=step.get("aside", [])), known)
        if lost := [n for n in aside if n not in fits and n not in things()]:
            raise SystemExit(f"arm/order.toml, step {number}, aside: nothing is called {', '.join(lost)}")
        held = [n for n in things() if n not in known and n not in THERE and not n.startswith("screws, ") and order.like(n, step.get("shows", {}))]
        comes = {n: [n] for n in now + held if moves(n)} | {t: units.pop(t) for t in step.get("takes", [])}
        later = lambda n: list(way).index(k) if (k := order.like(n, way)) else -1
        there = unit + [n for n in now if n not in comes and not bends(n) and not solids.bought_items.is_room(n)]
        there += [n for n in known if n in fits and n not in now and (k := order.like(n, step.get("shows", {}))) and not np.any(step["shows"][k])]      # shown in its place, as the mount on the bench that takes the camera
        for n in sorted(comes, key=later):                                  # one after the other, as the step lists their ways
            if look and (k := order.like(n, way)):
                before = [m for m in there + [m for t in comes if later(t) < later(n) for m in comes[t]] if m not in aside]
                bad += [f"step {number}, {w}" for m in comes[n] if moves(m) and (w := way_in(m, way[k], before, step.get("pose", {})))]
                done += 1
            elif look and (n not in now[:1] or drawn & set(unit)):           # what a unit begins with comes to nothing
                open_.append(f"{number} {n}")
        came.update(m for n in comes for m in comes[n])
        unit += [m for n in comes for m in comes[n]] + [n for n in now if n not in comes]
    print(f"Brought to their place past what is there: {done} parts and units" + (f", {len(bad)} of them cannot" if bad else ", all free"))
    bad += [f"step {n}: no way written for it in arm/order.toml" for n in open_]
    bad += held_fast(only)
    if not only:
        bad += [f"{n}: drawn, but no step of arm/order.toml brings it, so nothing proves its way in" for n in sorted(set(things()) - came - set(THERE)) if moves(n) and not n.startswith("screws, ")]
        bad += [] if harness.check() else ["not every cable is laid and plugged in"]
    return verdict(bad)


def current():
    return verdict(behind())


def verdict(bad):
    for b in bad:
        print("FAIL ", b)
    print("Verdict:", "FAIL" if bad else "pass")
    return 1 if bad else 0


def lines(only):
    """Has every border that can be seen its line, in these steps' pictures or in all?"""
    import manual_draw
    OUT.mkdir(parents=True, exist_ok=True)
    some = [p for p in pictures() if not only or p["number"] in only]
    for p in some:
        manual_draw.draw(p, camera(p), SIZE, OUT / "lines.png")
    print(f"Every border that can be seen has its line in {len(some)} pictures\nVerdict: pass")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    what = sys.argv[1] if len(sys.argv) > 1 else "ways"
    some = [int(a) for a in sys.argv[2:] if a.isdigit()]
    return dict(page=lambda: page(" ".join(sys.argv[2:])), current=current, ways=lambda: check(some), lines=lambda: lines(some))[what]() or 0


if __name__ == "__main__":
    raise SystemExit(main())
